#!/usr/bin/env python3
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parent.parent
metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
per_class = metrics["per_class_accuracy"]

doc = Document()

# Page setup
for s in doc.sections:
    s.top_margin = Inches(1); s.bottom_margin = Inches(1)
    s.left_margin = Inches(1); s.right_margin = Inches(1)

style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.15
style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for i, (sz, col) in enumerate([(16,(0x1F,0x3A,0x5F)),(13,(0x1F,0x3A,0x5F)),(12,(0x33,0x33,0x33))], start=1):
    hs = doc.styles[f'Heading {i}']
    hs.font.name = 'Calibri'; hs.font.size = Pt(sz); hs.font.color.rgb = RGBColor(*col)
    hs.font.bold = True
    hs.paragraph_format.space_before = Pt(14 if i==1 else 10)
    hs.paragraph_format.space_after = Pt(6)
    hs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

def p(text="", bold=False, italic=False, align=None, size=11, space_after=6, mono=False):
    par = doc.add_paragraph()
    if align is not None: par.alignment = align
    else: par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.space_after = Pt(space_after)
    run = par.add_run(text)
    run.bold = bold; run.italic = italic; run.font.size = Pt(size)
    if mono: run.font.name = 'Consolas'
    return par

def body(text):
    return p(text)

def bullet(text):
    par = doc.add_paragraph(style='List Bullet')
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.add_run(text)
    return par

def add_table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            r = cells[j].paragraphs[0].add_run(str(v)); r.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t

def mono_block(text):
    for line in text.strip().split("\n"):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(1)
        par.paragraph_format.left_indent = Inches(0.3)
        r = par.add_run(line if line else " ")
        r.font.name = 'Consolas'; r.font.size = Pt(8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ============ 1. TITLE PAGE ============
for _ in range(4): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Restaurant Menu & Diet Recommendation System", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=22)
p("A Neuro-Symbolic Approach", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=18)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Course: AIC372 Knowledge Representation and Reasoning", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("COMSATS University Islamabad, Attock Campus", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Team", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("Abdul Wahid", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("Faseeh", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("Daniyal Badshah", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(2): p("", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Submitted to: Dr. M. Sharif", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
p("Date: December 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
doc.add_page_break()

# ============ 2. ABSTRACT ============
doc.add_heading("Abstract", level=1)
body("Choosing a dish in a restaurant is rarely a purely visual decision. A dish that looks appealing may conflict with a diner's diet, trigger an allergy, exceed a calorie limit, or undermine a health goal, and none of these constraints can be read from a photograph alone. This project presents a neuro-symbolic restaurant menu and diet recommendation system that combines a deep learning perception component with an explicit, inspectable symbolic reasoning component. A ResNet-18 classifier, used as a frozen feature extractor with a small trained head, recognises dishes from photographs across 25 classes and achieves 77.0% top-1 accuracy on a held-out test set of 2,500 images. Its prediction is asserted into a hand-built knowledge base as a fact with provenance, where 597 hand-built facts describe 33 dishes, their ingredients, nutrition, allergens, diets and user profiles. Twenty-five logical rules, executed by a hand-built inference engine implementing unification, backward chaining with proof trees and forward chaining to fixpoint, then derive whether a dish should be recommended, avoided, treated with caution, or left without a verdict. Crucially, the system explains every verdict with a reasoning trace and withholds judgement when the visual prediction is uncertain, demonstrating how neural perception and symbolic reasoning can complement rather than replace each other.")
p("Keywords: neuro-symbolic AI; knowledge representation; inference engine; backward chaining; negation as failure; ResNet-18; Food-101; dietary recommendation.", italic=True)

# ============ 3. INTRODUCTION ============
doc.add_heading("1. Introduction", level=1)
body("Menus present diners with names, brief descriptions and, increasingly, photographs. What a menu does not present is the fit between a dish and a particular person. Two diners looking at the same plate face different decisions: a vegetarian must know whether a dish contains meat; a person with a nut allergy must know whether a sauce contains peanut; a person managing diabetes must weigh sugar and total energy; and a person training for muscle gain may actively prefer the high-protein option that another diner, aiming to lose weight, should avoid. These are not matters of taste alone. They are constraints, and constraints can be stated precisely, checked systematically and explained.")
body("A purely machine-learning approach handles only half of this problem. A dish classifier can answer the question 'what is in this photograph?' with impressive accuracy, but it cannot answer 'should this person eat it, and why?' A classifier's output is a probability distribution, not a justification. Conversely, a purely symbolic expert system can reason transparently about diets, allergies and goals, but it cannot see. It depends on a human correctly identifying and naming the dish in the first place, which is exactly the step at which a hurried diner, a unfamiliar cuisine, or a photograph shared without a caption can fail.")
body("Neuro-symbolic artificial intelligence offers a principled way to combine the two. The neural component performs perception: it maps raw pixels to a symbolic label. The symbolic component performs reasoning: it takes that label, together with curated knowledge about dishes, ingredients, nutrition and the user, and derives conclusions by applying explicit rules. Because the rules are explicit, every conclusion can be traced back through the facts and rules that produced it. Because the perception component is probabilistic, the interface between the two must handle uncertainty honestly rather than pretending that a weak prediction is a fact.")
body("This report describes such a system, built for the course AIC372 Knowledge Representation and Reasoning. The system accepts a dish photograph, classifies it, asserts the prediction into a knowledge base, and reasons about its suitability for a specific user profile. It returns one of a small set of outcomes: a recommendation, an avoidance verdict, a caution, a suggested alternative, or an explicit statement that no verdict can be given. The last outcome is a deliberate design feature. A system that advises on food in the presence of allergies and medical conditions must be able to say that it does not know.")
body("The remainder of this report is organised as follows. Section 2 describes the published work that this project implements and the extension that we declare openly. Section 3 presents the system architecture. Section 4 describes the deep learning model and its verified results. Sections 5 and 6 describe the knowledge base and the 25 rules. Section 7 describes the hand-built inference engine. Section 8 covers integration and user interfaces, Section 9 describes testing, and Section 10 presents results through worked examples. Section 11 states the limitations honestly, and Section 12 concludes.")

# ============ 4. IMPLEMENTED PAPER ============
doc.add_heading("2. The Implemented Paper: NutriRec and Our Declared Extension", level=1)
doc.add_heading("2.1 The NutriRec paper", level=2)
body("The paper implemented in this project is: Deng, X., & Tu, W. (2026), 'Personalized Nutrition-Aware Dietary Recommendation With Multimodal Large Language Models', IEEE Access, vol. 14, pp. 21791-21804, DOI 10.1109/ACCESS.2026.3660702. We refer to this work throughout as NutriRec.")
body("NutriRec is a multimodal large language model framework for personalised, nutrition-aware dietary recommendation. Its central idea is to build unified representations of meals from several modalities at once: textual descriptions, ingredient lists, nutrient profiles and images. By bringing these modalities into a single representation, the framework can reason about a meal as a whole rather than treating its name, its appearance and its nutritional content as unrelated signals. On top of these representations, NutriRec produces recommendations that are personalised, in the sense that they depend on the individual user, and nutrition-aware, in the sense that nutritional content is a first-class input to the recommendation rather than an afterthought displayed beside it.")
body("Three aspects of NutriRec motivated its selection. First, its problem is exactly the problem of this project: recommending food to a person in light of that person's nutritional needs. Second, it treats the meal image as a genuine input, which makes a vision component a faithful part of an implementation rather than an embellishment. Third, it insists on personalisation: the same dish can be a good recommendation for one user and a poor one for another, which is precisely the behaviour a rule-based system can model cleanly through user profiles, diets, allergies, conditions and goals.")
doc.add_heading("2.2 Our declared extension", level=2)
body("We state the following openly, because it is a declared extension and not a hidden deviation. NutriRec has no knowledge base, no logical rules, no inference engine and no reasoning traces. Its reasoning is performed inside a multimodal large language model. The course brief for AIC372, by contrast, requires exactly the components that NutriRec does not have: a hand-built knowledge base, a set of logical rules, a hand-built inference engine, and reasoning that can be inspected.")
body("We therefore implement NutriRec's problem and replace its large language model reasoning core with four components of our own: (a) a small convolutional neural network dish classifier, which supplies the visual perception that NutriRec obtains from its multimodal model; (b) a hand-built knowledge base of dishes, ingredients, nutrition, diets and users; (c) 25 logical rules that encode dietary suitability, allergy safety, goal fit, cautions and portion advice; and (d) a hand-built inference engine that applies those rules by backward and forward chaining and records a proof tree for every verdict.")
body("This substitution changes the character of the system in ways that are educationally valuable. Where a large language model produces fluent but unverifiable justification, our engine produces a proof tree in which every step names the rule applied and the facts used. Where a large language model might answer confidently on weak visual evidence, our system applies an explicit confidence threshold and can return an 'uncertain' outcome. The cost is equally clear: our knowledge is limited to what we encoded by hand, and our classifier is far smaller than a multimodal foundation model. Section 11 discusses these costs without minimising them. The benefit, for a Knowledge Representation and Reasoning course, is that the knowledge representation is the system: it can be read, tested, debated and corrected line by line.")

# ============ 5. ARCHITECTURE ============
doc.add_heading("3. System Architecture", level=1)
body("The system is a pipeline with a deliberately narrow boundary between its neural and symbolic halves. A dish photograph enters at one end; a verdict, a reasoning trace and, where appropriate, alternatives leave at the other. No component reaches around another: the classifier knows nothing about diets, and the inference engine knows nothing about pixels. They meet at a single function and a single fact type.")
body("The pipeline proceeds in five stages. First, the user selects or creates a profile and supplies a photograph, either through the command-line interface or through the Streamlit web interface. Second, the classifier in models/predict.py returns a pair consisting of a dish label and a confidence score. Third, engine/integrate.py asserts a predicted_dish/3 fact carrying the image identifier, the predicted dish and the confidence, together with provenance marking it as model output rather than curated knowledge. Fourth, the inference engine reasons over the knowledge base, the rules and the newly asserted fact: rule R-14 accepts the prediction if its confidence reaches the threshold, rule R-16 connects the image to the final verdict for the matched dish, and the dietary rules determine what that verdict is. Fifth, the result is presented with its reasoning trace, any cautions or portion advice, and any safe alternatives.")
add_table(
    ["Stage", "Component", "Input", "Output"],
    [
        ["1. Input", "CLI (app/main.py) / Streamlit UI (app/web.py)", "Photo + user profile", "Image + user identifier"],
        ["2. Perception", "models/predict.py (ResNet-18)", "Dish photograph", "(label, confidence)"],
        ["3. Bridging", "engine/integrate.py", "(label, confidence)", "predicted_dish/3 fact with provenance"],
        ["4. Reasoning", "engine/ (backward + forward chaining)", "KB facts + 25 rules + prediction fact", "Verdict + proof tree + alternatives"],
        ["5. Presentation", "CLI / Streamlit UI", "Verdict + trace", "Readable answer with explanation"],
    ])
body("Two interfaces expose the same pipeline. The command-line interface in app/main.py supports direct queries and a --demo mode that runs the seven demonstration queries Q1 to Q7 described in Section 10. The Streamlit interface in app/web.py provides the three fully-profiled demonstration users, a custom profile form, and photo upload, so that a user can test the system with their own dish photograph and their own constraints. A pipeline module in app/pipeline.py holds the shared logic so that the two interfaces cannot drift apart in behaviour.")
body("The architectural decision that matters most is the narrowness of the bridge. The classifier's entire contribution to the symbolic world is one fact type, predicted_dish(Image, Dish, Confidence), plus image_shown_by/2 recording who presented the image. Everything else the engine concludes is derived from curated facts and rules. This means the symbolic component can be tested completely without the classifier, by asserting prediction facts by hand, and the classifier can be evaluated completely without the engine, on labelled images. Section 9 exploits exactly this separation.")

# ============ 6. DL MODEL ============
doc.add_heading("4. Deep Learning Model", level=1)
doc.add_heading("4.1 Dataset", level=2)
body("The classifier is trained on a subset of Food-101 (Bossard, Guillaumin and Van Gool, 2014), restricted to 25 dish classes. The subset contains 7,500 training images, 1,250 validation images and 2,500 test images. The 25 classes are listed in Table 1 together with their per-class test accuracies. Restricting the dataset to 25 classes was a practical decision: it keeps training feasible on CPU while still covering a menu varied enough to exercise the knowledge base, including salads, grilled and fried dishes, noodles, desserts and dishes containing common allergens.")
doc.add_heading("4.2 Architecture and training", level=2)
body("The model is ResNet-18 from torchvision, initialised with IMAGENET1K_V1 weights. The ResNet backbone is frozen and used as a feature extractor: image features are computed once and cached, and only a small classification head is trained. The head consists of Dropout with rate 0.2 followed by a Linear layer mapping the 512-dimensional feature vector to 25 class scores. Training uses the Adam optimiser with learning rate 0.001, weight decay 0.0001, batch size 32, for 60 epochs on the cached frozen features, with random seed 42. Training took approximately 14 minutes of CPU wall time (822.9 seconds as recorded in models/metrics.json).")
body("We explain the frozen-backbone, no-augmentation choice honestly: it is a CPU-budget trade-off, not a claim that it is the best possible training regime. Caching frozen features reduces each epoch to training a linear head on precomputed vectors, which is what makes 60 epochs feasible in about 14 minutes on CPU. The costs are real. The backbone cannot adapt its features to food-specific distinctions, no augmentation is applied beyond resizing and centre-cropping, and deeper layers are never fine-tuned. Section 11 lists the resulting accuracy ceiling as a limitation. Within the project's constraints, however, the trade-off is defensible: the purpose of the classifier in a neuro-symbolic system is to supply a reliable symbolic label with a calibrated sense of confidence, and the symbolic layer is explicitly designed to refuse to act when that confidence is low.")
doc.add_heading("4.3 Verified results", level=2)
body("On the held-out test set of 2,500 images, the model achieves a top-1 accuracy of 77.0%. Validation accuracy is 72.4%. As an independent check, the trained model was re-measured on a fresh sample of 100 images and classified 80 of 100 correctly, which is consistent with the test-set figure and gives no indication that the headline number is an artefact of a particular split.")
body("Per-class performance varies in ways that are interpretable. The strongest classes are french_fries at 93%, pizza at 92%, fried_rice at 92%, pho at 91%, pad_thai at 91% and dumplings at 91%. These dishes have distinctive shapes, containers or presentations. The weakest classes are tacos at 52%, chicken_curry at 55%, ramen at 60%, grilled_salmon at 61% and nachos at 62%. These are dishes whose appearance overlaps with neighbours: tacos share components and presentation with nachos, curries vary widely in colour and vessel, and ramen is visually close to other noodle soups such as pho. This pattern matters for the integrated system, because it is precisely on visually ambiguous dishes that the confidence threshold in rule R-14 earns its place.")
rows = [[name.replace("_"," "), f"{acc*100:.0f}%"] for name, acc in sorted(per_class.items())]
add_table(["Dish class", "Test accuracy"], rows)
p("Table 1: Per-class test accuracy for all 25 classes, as recorded in models/metrics.json (test set: 2,500 images; overall top-1 accuracy 77.0%).", italic=True, size=9)

# ============ 7. KB ============
doc.add_heading("5. Knowledge Base Design", level=1)
body("The knowledge base contains 597 hand-built facts, organised under a registry of 45 predicates. Every predicate is declared in kb/vocabulary.py with its arity, its meaning and its layer: fact predicates are stored, while derived predicates exist only as rule conclusions and are never stored. This discipline is enforced by the test suite, which checks that no predicate is used anywhere that has not first been registered. The distinction is not bureaucratic. It is what guarantees that a conclusion such as recommended/2 is genuinely derived rather than accidentally asserted.")
body("The knowledge base describes 33 dishes: the 25 classes recognised by the classifier, plus 8 additional menu-only dishes that exist as alternatives. Each dish is described by its cuisine and category through dish/3, by its distinguishing ingredients through contains/2, and by a full per-serving nutrition panel: calories, protein, carbohydrates, fat, sugar, sodium and fibre, together with a spiciness level. Dishes also carry tags and allergen information indirectly but rigorously, through the classes of their ingredients, so that an allergen conclusion is always grounded in an ingredient that is actually listed for the dish.")
body("Ingredients are organised by an ingredient-to-class taxonomy through ingredient_class/2. Classes include, among others, meat, seafood, dairy, egg, nut and gluten-bearing grain classes. Dish categories are likewise organised by category_parent/2 edges, forming a recursive taxonomy in which, for example, a grilled dish is also a main dish and, ultimately, a dish. Rule R-20 walks this taxonomy recursively, and rule R-19 uses it to find alternatives that genuinely resemble the dish being replaced.")
body("Diets are defined as facts, not as code. The knowledge base defines vegan, vegetarian, gluten-free, diabetic and low-calorie diets. For each diet, diet_avoids/2 facts state which ingredient classes the diet excludes, and diet_limits_calories/2 facts state calorie caps where the diet imposes them. Because diets are data, adding a diet means adding facts, and the inheritance rule R-04 can derive further restrictions, such as vegan inheriting every vegetarian restriction, without any change to the engine.")
body("Three users are fully profiled for demonstration. Ali follows a vegetarian diet and has a muscle-gain goal. Sara has a nut allergy, a weight-loss goal and hypertension. Bilal has diabetes, a body-mass index of 31.2 and a maintenance goal. These three profiles were chosen because they exercise different parts of the rule set: Ali exercises diet suitability and protein-based goal fit; Sara exercises the allergy exception, the calorie cap and the sodium caution; Bilal exercises the diabetes caution and the case in which the system must withhold a recommendation. User facts include diet, allergy, goal, medical conditions, body-mass index, age and dislikes, although, as Section 11 notes, not all of these are yet used by any rule.")
body("One design point deserves emphasis. The predicate recommended/2 is deliberately not a fact. No dish is stored as recommended for anyone. Recommendation exists only as the conclusion of rule R-09, derived afresh for each dish and user from suitability, allergy safety and goal fit. That is the point of the exercise: if recommendations were stored, the knowledge base would be a lookup table and the inference engine would be decoration.")

# ============ 8. RULES ============
doc.add_heading("6. The 25 Rules", level=1)
body("The rule base in kb/rules.py contains exactly 25 numbered rules, R-01 to R-25. Support predicates such as violates_diet, violates_allergy and calorie_limit are folded into the rules they serve, as additional clauses of R-02, R-03 and R-05 respectively, so the numbered list remains the single source of truth. Table 2 lists every rule with its name and a one-line statement of its meaning.")
rules = [
 ("R-01","forbidden_for_diet","An ingredient is forbidden for a diet when its class is avoided by that diet."),
 ("R-02","suitable_for","A dish is suitable for a diet unless it violates the diet (negation as failure)."),
 ("R-03","allergy_safe","A dish is allergy-safe unless an allergen-class ingredient is present (negation as failure)."),
 ("R-04","diet_inheritance_vegan","The vegan diet inherits all vegetarian restrictions, recursively."),
 ("R-05","within_calorie_goal","A dish is within the calorie goal when its calories are at or below the user's limit, from the diet cap or the 550 kcal weight-loss cap."),
 ("R-06","protein_rich","A dish is protein-rich when it provides at least 25 g of protein."),
 ("R-07","goal_fit (calorie goals)","For weight-loss and maintenance goals, a dish fits when it is within the calorie goal."),
 ("R-08","goal_fit (muscle gain)","For a muscle-gain goal, a dish fits when it is protein-rich."),
 ("R-09","recommended","A dish is recommended when it is diet-suitable, allergy-safe and goal-fit."),
 ("R-10","avoid_allergy","Hard block: a dish containing the user's allergen class must be avoided."),
 ("R-11","avoid_diet_violation","A dish that is not suitable for the user's diet must be avoided."),
 ("R-12","final_verdict_avoid","Any avoid conclusion decides the final verdict (exception priority)."),
 ("R-13","final_verdict_recommended","A recommendation stands as the final verdict only if no avoid conclusion exists."),
 ("R-14","dish_matches_image","Deep learning bridge: a prediction with confidence at least 0.60 is accepted as the dish."),
 ("R-15","uncertain_prediction","A prediction below 0.60 with no confident match is uncertain, and no verdict may fire from it."),
 ("R-16","verdict_for_image","The verdict for a photograph is the final verdict of the matched dish (derivation depth 4)."),
 ("R-17","meal_candidate_high","Top-ranked recommendations, defined in a goal-specific way."),
 ("R-18","meal_candidate_ok","A dish is an ordinary candidate when it is recommended but not top-ranked."),
 ("R-19","safe_swap","For an avoided dish, a recommended alternative sharing a category is a safe swap."),
 ("R-20","category_member","Recursive taxonomy walk over dish categories and their parents."),
 ("R-21","shares_ingredient","Two different dishes that share an ingredient are related."),
 ("R-22","daily_pick","The dish in the user's own photograph, when recommended, is the daily pick."),
 ("R-23","caution_high_sugar_diabetes","A warning for diabetic users when a dish has at least 20 g of sugar."),
 ("R-24","caution family","Hypertension triggers a sodium warning at 800 mg or more; heart disease triggers a fat warning at 30 g or more."),
 ("R-25","portion_advice","Obesity or a weight-loss goal, combined with a dish of 700 kcal or more, triggers half-portion advice."),
]
add_table(["Rule","Name","Meaning"], rules)
p("Table 2: The 25 rules of the system, as implemented in kb/rules.py.", italic=True, size=9)
body("Several logical mechanisms required by the course brief appear across the rule set, and each appears where it is semantically needed rather than as a token gesture. Negation as failure is used in 6 rules: R-02, R-03, R-11, R-13, R-15 and R-18. In each case the negation expresses a genuine closed-world judgement: a dish is suitable because no violation can be proved, and a recommendation stands because no avoidance can be proved. Recursion appears in R-04, where diet inheritance is defined over diet_avoids itself, and in R-20, where category membership is defined over its own conclusions. Numeric comparisons appear in 7 rules: R-05, R-06, R-14, R-15, R-23, R-24 and R-25, covering calorie limits, the protein threshold, the confidence threshold and the caution thresholds. Disjunction appears in R-17, where the definition of a top-ranked candidate differs by goal, and in R-25, where either of two user conditions triggers the same advice.")
body("The interaction between R-12 and R-13 deserves separate comment, because it is the system's conflict-resolution policy. A dish can simultaneously satisfy the recommendation rule and trigger an avoidance rule. Pad Thai for Sara, examined in Section 10, is exactly such a case. The policy is that safety wins: R-12 states that any avoid conclusion decides the verdict, and R-13 states that a recommendation becomes the final verdict only when no avoid conclusion exists. The engine additionally records an explicit conflict note in the trace when both paths succeed, so the user sees not only the outcome but the fact that a conflict occurred and how it was resolved.")

# ============ 9. ENGINE ============
doc.add_heading("7. Inference Engine", level=1)
body("The inference engine is hand-built in pure Python using only the standard library. It occupies approximately 800 lines across the modules of engine/: terms, unify, kb, backward, forward, tracer and integrate. No logic-programming library is used. Every mechanism described in this section was implemented for this project, which is the point of the exercise: the engine is not a wrapper around someone else's reasoner.")
body("Terms are represented as immutable structures distinguishing constants, variables and compound terms, with anonymous variables supported for positions whose value is irrelevant, such as the reason argument in a check for the mere existence of an avoid conclusion. Unification follows Robinson's algorithm and includes the occurs check, so that a variable can never be unified with a term containing itself. Omitting the occurs check is a common shortcut in small engines; we include it because a cyclic substitution produces exactly the kind of silent nonsense that a reasoning system presented to users must not produce.")
body("Backward chaining is SLD resolution over the rule base. A query goal is unified with rule heads; the resulting subgoals are solved left to right; and facts, rule conclusions and built-in comparisons are handled uniformly as goal types, alongside explicit negation-as-failure and disjunction goals. As each goal succeeds or fails, the tracer records the step, so a completed derivation yields a proof tree that can be printed as the reasoning trace shown to the user. These traces are not reconstructed after the fact from a summary; they are the derivation itself, recorded as it happened.")
body("Forward chaining runs the same rule base in the opposite direction, repeatedly deriving new facts until a fixpoint is reached. Starting from the base knowledge base, forward chaining derives 1,145 facts in 2 rounds. This is used both as a demonstration that the rule base is productive and as a consistency instrument: the derived closure can be inspected as a whole, which makes unintended conclusions visible in a way that one query at a time does not.")
body("Conflict resolution is implemented as exception priority. When both an avoid conclusion and a recommended conclusion are derivable for the same dish and user, the final verdict is avoid, by rules R-12 and R-13, and the tracer inserts an explicit CONFLICT note into the trace at the point of resolution. Loop safety is addressed in three ways: a depth cap on derivations, a visited-goal guard that prevents the same goal from being re-entered indefinitely along a single path, and the finiteness of the fact base itself. Together these guarantee that queries over this knowledge base terminate, including the recursive rules R-04 and R-20, whose recursion is over finite taxonomies.")

# ============ 10. INTEGRATION ============
doc.add_heading("8. Integration and Interfaces", level=1)
body("The boundary between the deep learning and symbolic components is one function wide. models/predict.py exposes prediction as a pair, (label, confidence). Nothing else about the model, not its architecture, its features or its logits, is visible to the symbolic side. engine/integrate.py consumes that pair and asserts a predicted_dish/3 fact into the knowledge base, tagged with provenance identifying it as model output. Provenance matters: curated facts and model assertions have different epistemic status, and the knowledge base records which is which, so a model assertion can be retracted or replaced without touching curated knowledge.")
body("From that single asserted fact, the ordinary rules take over. R-14 decides whether the prediction is confident enough to count as a match. R-15 derives uncertainty when it is not. R-16 derives the verdict for the image from the final verdict for the dish, at derivation depth 4: image to matched dish, dish to recommendation or avoidance, and those in turn to suitability, allergy safety and goal fit. R-22 can then promote a recommended photographed dish to the user's daily pick. No special-case code path exists for photographs in the dietary rules themselves, which is as it should be: once a dish is identified, a photographed dish and a named dish are the same thing.")
body("The command-line interface in app/main.py allows dishes, users and photographs to be queried directly, and its --demo mode runs the seven demonstration queries Q1 to Q7 in sequence, which is the mode used for classroom demonstration. The Streamlit web interface in app/web.py presents the same capabilities in a browser: the three demonstration profiles can be selected directly, a custom profile can be built through a form covering diet, allergies, conditions and goal, and a photograph can be uploaded for classification and reasoning. Both interfaces call the shared pipeline in app/pipeline.py.")

# ============ 11. TESTING ============
doc.add_heading("9. Testing", level=1)
body("Testing was treated as part of the system rather than as a final inspection. The pytest suite contains 55 tests, all passing: 34 symbolic-backend tests covering unification, the engine, the knowledge base and the rules, and 21 query tests. Within tests/test_queries.py, more than 15 queries carry expected outputs, so that the behaviour demonstrated in Section 10 is locked in as regression tests rather than merely observed once. The seven demonstration queries Q1 to Q7 are exercised as part of this suite.")
body("Beyond the unit and query tests, the integrated system was subjected to adversarial checks directed at its failure behaviour, which for a system giving food advice matters as much as its success behaviour. Eight hostile command-line inputs were supplied, covering malformed, missing and nonsensical arguments; each produced a friendly error rather than a crash or a spurious answer. Non-food images were presented to the classifier and produced confidences of 0.159 and 0.266, both below the 0.60 threshold, so the system returned an uncertain outcome and issued no false verdict. A missing image file produced a clean error. These results support the central safety claim of the design: when the system does not know, it says so, instead of filling the gap with a confident guess.")
body("One practical note is recorded honestly: the full test suite takes approximately 2 minutes to run, largely because of the forward-chaining closure tests, and it is therefore not run live during the demonstration. It is run before the demonstration, and its results are reported as they stand.")

# ============ 12. RESULTS ============
doc.add_heading("10. Results", level=1)
body("This section presents the system's behaviour through its seven demonstration queries, using the real outputs of the system. Together they cover recommendation, explanation, exception handling, conflict resolution, honest failure and graceful failure.")
doc.add_heading("10.1 Q1: What is recommended for Ali?", level=2)
body("Asked which dishes are recommended for Ali, the vegetarian user with a muscle-gain goal, the system returns egg_white_omelette and quinoa_bowl. Both dishes are suitable for a vegetarian diet, raise no allergy issue for Ali, and satisfy the muscle-gain goal through rule R-08, which requires a dish to be protein-rich under R-06. The answer is short because the reasoning, not the list, is the substance, and that reasoning is the subject of Q2.")
doc.add_heading("10.2 Q2: Why is quinoa_bowl recommended for Ali?", level=2)
body("Asked to justify the recommendation of quinoa_bowl for Ali, the system returns the proof tree of the derivation. The verdict follows rule R-09, which requires three conditions. Suitability follows R-02: no ingredient of quinoa_bowl can be proved to violate Ali's vegetarian diet, a closed-world conclusion reached by negation as failure. Allergy safety follows R-03: no allergen-class ingredient for Ali can be proved present. Goal fit follows R-08 and then R-06: quinoa_bowl provides 27 g of protein, which meets the threshold of 25 g. The proof tree, as produced by the tracer, is reproduced below.")
mono_block("""final_verdict(quinoa_bowl, ali, recommended)        [R-13]
  recommended(quinoa_bowl, ali)                      [R-09]
    user_diet(ali, vegetarian)                       [fact]
    suitable_for(quinoa_bowl, vegetarian)            [R-02]
      dish(quinoa_bowl, _, _)                        [fact]
      NOT violates_diet(quinoa_bowl, vegetarian)     [NAF: no proof found]
    allergy_safe(quinoa_bowl, ali)                   [R-03]
      dish(quinoa_bowl, _, _)                        [fact]
      NOT violates_allergy(quinoa_bowl, ali)         [NAF: no proof found]
    goal_fit(quinoa_bowl, ali)                       [R-08]
      user_goal(ali, muscle_gain)                    [fact]
      protein_rich(quinoa_bowl)                      [R-06]
        protein_g(quinoa_bowl, 27)                   [fact]
        27 >= 25                                     [comparison]
  NOT avoid(quinoa_bowl, ali, _)                     [NAF: no proof found]""")
body("The tree illustrates the explanatory standard the symbolic layer provides. A user, a teacher or a developer can challenge any line of it: dispute the protein figure, dispute the threshold, or dispute the closed-world step. Each challenge has a precise location. No comparable challenge can be posed to the internal activations of a neural network.")
doc.add_heading("10.3 Q3: Pad Thai for Sara - avoidance, conflict and alternatives", level=2)
body("Asked for a verdict on pad_thai for Sara, the system returns AVOID. Pad Thai contains peanut; peanut belongs to the nut class; and Sara has a nut allergy. Rule R-10 therefore derives an avoidance conclusion on allergy grounds, and rule R-12 gives that conclusion priority as the final verdict. Notably, the recommendation path through R-09 also succeeds for this dish and user, so the trace prints an explicit CONFLICT line recording that both conclusions were derived and that the avoidance conclusion prevailed under the exception-priority policy. This is the correct behaviour for a safety constraint: an allergy is not a preference to be weighed against other merits, and the system does not weigh it.")
body("The same query also produces a caution: pad_thai has a sodium content of 1100 mg, which exceeds the 800 mg threshold in rule R-24, and Sara has hypertension, so the system adds a high_sodium_hypertension caution. Finally, rule R-19 derives safe_swap alternatives: recommended dishes for Sara that share a category with the avoided dish, giving the user somewhere to go rather than only something to avoid.")
doc.add_heading("10.4 Q4: Verdicts from photographs", level=2)
body("Two photograph queries show the integrated system at its best and at its most honest. In the first, a pizza photograph is presented for Bilal, the user with diabetes. The classifier predicts pizza with a confidence of 0.995, which rule R-14 accepts as a match. Reasoning then proceeds, but no recommendation is derived for Bilal's diabetic profile: pizza, at 850 kcal, does not fit, and the system withholds a verdict rather than recommending the dish. The perception was confident and correct; the reasoning declined to endorse. That separation is the neuro-symbolic design working as intended.")
body("In the second, a sushi photograph is presented for Sara. The classifier's top prediction is sushi, but at a confidence of only 0.431, below the 0.60 threshold. Rule R-15 therefore derives an uncertain prediction, and no verdict is issued. We describe this as an honest failure rather than disguising it: the dish probably was sushi, and a system that always guessed would have been right on this occasion, but a system that guesses on food advice will eventually be confidently wrong about an allergen. The threshold trades occasional silence for the avoidance of false assurance.")
doc.add_heading("10.5 Q5: Forward chaining closure", level=2)
body("Running forward chaining from the base knowledge base derives 1,145 facts in 2 rounds before reaching a fixpoint. This closure includes diet inheritances, suitability and allergy-safety conclusions, recommendations and avoidances for the profiled users, category memberships through the recursive taxonomy, shared-ingredient relations and ranked meal candidates. The size of the closure relative to the 597 stored facts is a useful measure of how much of the system's knowledge is genuinely derived: the stored base is the smaller part of what the system knows.")
doc.add_heading("10.6 Q7: Graceful failure - a vegan dessert under 300 kcal", level=2)
body("Asked for a vegan dessert under 300 kcal, the system finds nothing and explains why, rather than returning an empty list. The two candidate desserts each fail on a stated ground: chocolate_cake, at 450 kcal, exceeds the calorie bound and is not vegan; ice_cream, at 280 kcal, satisfies the calorie bound but contains dairy and egg and therefore fails the vegan requirement. Graceful failure of this kind is only possible because the system reasons with explicit facts: it can identify the near misses and name the exact condition each one violates, which turns a dead end into useful information.")

# ============ 13. LIMITATIONS ============
doc.add_heading("11. Limitations", level=1)
body("The following limitations are stated plainly. Several of them were found by testing our own system adversarially, and we regard reporting them as part of the work rather than as an admission extracted from it.")
items = [
 ("Portion advice does not use body-mass index.", "Rule R-25 does not use BMI. The facts user_bmi, user_age and user_dislikes are collected in user profiles but are currently rule-dead: no rule reads them, so they have no effect on any conclusion. Profiles therefore carry data that the reasoning ignores, which should be corrected before the profiles are presented as fully used."),
 ("Only verdicts carry proof traces.", "Caution, portion-advice and meal-candidate answers carry no proof trace; only verdicts do. A user can ask why a dish was avoided and receive a full derivation, but cannot ask the same question, with the same rigour, about why a caution was issued."),
 ("Safe-swap lists are broad.", "The alternative lists produced by rule R-19 can be broad, because the recursive category walk in R-20 can ascend to a root category shared by many dishes and return up to 26 dishes. A list that long is a catalogue, not a suggestion, and ranking or narrowing it remains future work."),
 ("Negation as failure under a depth cap is a policy.", "Negation as failure is evaluated under the engine's depth cap, so 'no proof found' means no proof found within the search bound. Relatedly, query errors are masked as 'No proof found' by design, which keeps the interface friendly but can conceal a malformed query behind the same message as a genuine negative result."),
 ("The classifier has an accuracy ceiling.", "Deep learning accuracy is limited by the frozen backbone, the absence of augmentation and the absence of fine-tuning of deeper layers, all consequences of the CPU budget described in Section 4. The 77.0% test accuracy should be read with that ceiling in mind."),
 ("The closed-world assumption depends on knowledge base completeness.", "Under the closed-world assumption, an ingredient missing from the knowledge base is treated as absent. Suitability and allergy-safety conclusions are therefore only as reliable as the ingredient lists are complete. Knowledge base completeness is assumed, not verified against the real dishes."),
 ("The confidence threshold is a policy choice.", "The 0.60 threshold in rules R-14 and R-15 is a policy choice, not a learned or calibrated value. A different threshold would trade false verdicts against silence differently, and the choice has not been optimised on validation data."),
 ("Nutrition values are estimates, and the system is not medical advice.", "Nutrition values are per-serving estimates assembled for a course project. The system is an educational artefact: it is not medical or dietary advice, and it must not be used as a substitute for professional guidance, particularly in relation to allergies and medical conditions."),
 ("The test suite is slow.", "The test suite takes approximately 2 minutes to run, so it is not run live during the demonstration, as noted in Section 9."),
]
for title, text in items:
    par = doc.add_paragraph(style='List Number')
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = par.add_run(title + " "); r.bold = True
    par.add_run(text)

# ============ 14. CONCLUSION ============
doc.add_heading("12. Conclusion", level=1)
body("This project set out to build a system that could look at a dish, know who was asking, and give an answer it could defend. The result is a neuro-symbolic pipeline in which a ResNet-18 classifier achieving 77.0% top-1 accuracy on 2,500 test images supplies symbolic labels, and a hand-built knowledge base of 597 facts, 25 rules and a hand-built inference engine turn those labels into verdicts, cautions, alternatives and explanations.")
body("Three lessons stand out. The first is that the interface between perception and reasoning is where such systems succeed or fail: a single fact type with provenance, and an explicit confidence threshold, were sufficient to keep the two halves honest with each other. The second is that explanation is not an add-on. Because the proof tree is the derivation itself, explaining a verdict costs nothing extra, and the same trace that reassures a user also debugs the system for its developers. The third is that refusal is a capability. In two of the most instructive demonstrations, the system's correct behaviour was to withhold a verdict: once because a confidently recognised dish did not fit the user's profile, and once because the recognition itself was not confident enough. A recommender that cannot decline to answer is not safe to ask about allergies.")
body("Relative to NutriRec, whose problem this project implements, our declared extension replaces a large language model's opaque reasoning with explicit knowledge representation. That replacement narrows the system's coverage to what we encoded by hand, and Section 11 has not hidden the consequences. What it buys is complete inspectability: every fact can be read, every rule can be debated, and every conclusion can be traced to its grounds. For a course in Knowledge Representation and Reasoning, that trade is the subject itself, and we consider it well made. Natural future work follows directly from the limitations: using the profile facts that are currently rule-dead, extending proof traces to cautions and portion advice, ranking safe-swap alternatives, calibrating the confidence threshold, and fine-tuning the classifier where compute allows.")

# ============ 15. REFERENCES ============
doc.add_heading("References", level=1)
refs = [
 "Bossard, L., Guillaumin, M., & Van Gool, L. (2014). Food-101 - Mining Discriminative Components with Random Forests. In Proceedings of the European Conference on Computer Vision (ECCV).",
 "Deng, X., & Tu, W. (2026). Personalized Nutrition-Aware Dietary Recommendation With Multimodal Large Language Models. IEEE Access, 14, 21791-21804. https://doi.org/10.1109/ACCESS.2026.3660702",
 "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep Residual Learning for Image Recognition. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 770-778.",
 "PyTorch and torchvision documentation. PyTorch Foundation. Available at: https://pytorch.org/",
 "Streamlit documentation. Snowflake Inc. Available at: https://docs.streamlit.io/",
 "Course brief for AIC372 Knowledge Representation and Reasoning, COMSATS University Islamabad, Attock Campus: requirement for a hand-built knowledge base, a set of logical rules (20-25), a hand-built inference engine and reasoning traces, implementing and extending a recent published paper.",
]
for ref in refs:
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    par.paragraph_format.left_indent = Inches(0.3)
    par.paragraph_format.first_line_indent = Inches(-0.3)
    par.add_run(ref).font.size = Pt(10)

# ============ 16. CONTRIBUTIONS ============
doc.add_heading("Appendix: Team Contributions", level=1)
add_table(["Team member","Contribution"],
 [
  ["Abdul Wahid","Deep learning model, DL-symbolic integration, and paper methodology (NutriRec implementation and declared extension)."],
  ["Faseeh","Knowledge base design and construction, and the 25 rules."],
  ["Daniyal Badshah","Inference engine, query interface and reasoning traces, and report and slides assembly."],
 ])
body("All members contributed to testing, demonstration preparation and review of the final system. The contribution split follows the three natural layers of a neuro-symbolic system (perception, knowledge and reasoning) so that each member owned one layer end to end and was responsible for its interface with the others.")

out = ROOT / "report" / "KRR_Diet_Recommendation_Project_Report.docx"
doc.save(str(out))
print(f"Saved {out}")
