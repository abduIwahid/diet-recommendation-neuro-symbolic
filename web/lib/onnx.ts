import labels from "./labels.json";
import type { Prediction } from "./types";

/**
 * Browser dish recognition with the int8 ONNX export of the ResNet-18.
 * Preprocessing mirrors models/predict.py exactly:
 *   Resize(256) on the shorter side -> CenterCrop(224) -> ToTensor ->
 *   Normalize(ImageNet mean/std).
 * Canvas bilinear resampling approximates PIL bilinear closely; the int8
 * model was verified against fp32 on the demo photos before export.
 */

type OrtModule = typeof import("onnxruntime-web");
type Session = Awaited<ReturnType<OrtModule["InferenceSession"]["create"]>>;

let sessionPromise: Promise<{ ort: OrtModule; session: Session }> | null = null;

export function loadModel(onStatus?: (msg: string) => void) {
  if (!sessionPromise) {
    sessionPromise = (async () => {
      onStatus?.("Loading the recognition model (11 MB, first time only)");
      // Plain WASM entry: the default bundle asks for the jsep (WebGPU)
      // runtime files, which we deliberately do not ship.
      const ort = await import("onnxruntime-web/wasm");
      ort.env.wasm.wasmPaths = "/ort/";
      ort.env.wasm.numThreads = 1;
      const session = await ort.InferenceSession.create(
        "/models/dish_cnn_int8.onnx",
        { executionProviders: ["wasm"] },
      );
      onStatus?.("Model ready");
      return { ort, session };
    })().catch((err) => {
      sessionPromise = null;
      throw err;
    });
  }
  return sessionPromise;
}

const MEAN = [0.485, 0.456, 0.406];
const STD = [0.229, 0.224, 0.225];

async function imageToTensorData(source: Blob | string): Promise<Float32Array> {
  const url = typeof source === "string" ? source : URL.createObjectURL(source);
  try {
    const img = await new Promise<HTMLImageElement>((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = () => reject(new Error("Could not read that image file."));
      el.src = url;
    });
    // Resize shorter side to 256 (torchvision Resize(256) semantics).
    const scale = 256 / Math.min(img.naturalWidth, img.naturalHeight);
    const rw = Math.round(img.naturalWidth * scale);
    const rh = Math.round(img.naturalHeight * scale);
    const resized = document.createElement("canvas");
    resized.width = rw;
    resized.height = rh;
    const rctx = resized.getContext("2d")!;
    rctx.imageSmoothingEnabled = true;
    rctx.imageSmoothingQuality = "high";
    rctx.drawImage(img, 0, 0, rw, rh);
    // Center crop 224x224.
    const crop = document.createElement("canvas");
    crop.width = 224;
    crop.height = 224;
    const cctx = crop.getContext("2d")!;
    cctx.drawImage(resized, (rw - 224) / 2, (rh - 224) / 2, 224, 224, 0, 0, 224, 224);
    const { data } = cctx.getImageData(0, 0, 224, 224);
    const out = new Float32Array(3 * 224 * 224);
    const plane = 224 * 224;
    for (let i = 0; i < plane; i++) {
      for (let c = 0; c < 3; c++) {
        out[c * plane + i] = (data[i * 4 + c] / 255 - MEAN[c]) / STD[c];
      }
    }
    return out;
  } finally {
    if (typeof source !== "string") URL.revokeObjectURL(url);
  }
}

export async function recogniseDish(
  source: Blob | string,
  onStatus?: (msg: string) => void,
): Promise<Prediction[]> {
  const { ort, session } = await loadModel(onStatus);
  onStatus?.("Recognising the dish in your browser");
  const input = new ort.Tensor("float32", await imageToTensorData(source), [1, 3, 224, 224]);
  const feeds: Record<string, InstanceType<OrtModule["Tensor"]>> = {};
  feeds[session.inputNames[0]] = input;
  const results = await session.run(feeds);
  const logits = results[session.outputNames[0]].data as Float32Array;
  const max = Math.max(...logits);
  const exps = Array.from(logits, (v) => Math.exp(v - max));
  const sum = exps.reduce((a, b) => a + b, 0);
  return exps
    .map((v, i) => ({ label: labels[i], confidence: v / sum }))
    .sort((a, b) => b.confidence - a.confidence)
    .slice(0, 3);
}
