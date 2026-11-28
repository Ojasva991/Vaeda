"""
Local reference list of medicines commonly used in India (~200 entries).

PURPOSE: give a short, plain-language overview of a medicine instantly and
offline-of-AI, and let the interaction checker recognise Indian BRAND names
(Dolo, Ecosprin, Pantocid...) and combination tablets (Combiflam...).

*********************************************************************
WARNING - FOR REVIEWERS AND DEVELOPERS
This file is a REFERENCE OVERVIEW for general awareness. It is NOT medical
advice, NOT a prescribing guide and NOT a complete drug database. Nobody
should start, stop, change or combine a medicine because of it. The text
shown to users repeats this warning. A doctor or pharmacist must review
every entry before the app is used by real patients.
*********************************************************************

READ THIS BEFORE TRUSTING THE TEXT:
- The entries were drafted by an AI assistant from general pharmacology
  knowledge. They have NOT been reviewed by a doctor or pharmacist yet.
  Have a pharmacist/doctor review this file before the app is used by real
  patients or cited in a paper (see REVIEW_STATUS below).
- No doses, schedules or personal advice are given on purpose.
- Brand names are examples only; the same brand can differ by company or
  change over time. Always read the strip/pack.
- "Not in this list" never means "unsafe" or "does not exist".

FORMAT of each line in _RAW (fields separated by " | "):
  generic name | brand names (comma separated, may be empty) | class |
  used for | key cautions | components (for combinations, joined with +) |
  interaction group (name used in corpus.py, when the generic itself is
  not listed there, e.g. escitalopram -> ssris). Only set when the listed
  interactions genuinely apply to the whole class. Deliberately NOT set
  for e.g. azithromycin (the clarithromycin entries are CYP3A4-specific),
  rosuvastatin, ticagrelor, oxcarbazepine and the DOAC blood thinners,
  where the entries in corpus.py are specific to another drug.
"""

from dataclasses import dataclass

REVIEW_STATUS = "unreviewed"  # change to "reviewed by <name>, <date>" after clinical review

_RAW = """
Paracetamol | Dolo 650, Crocin, Calpol, Metacin | Pain and fever reliever | Fever and mild to moderate pain | Too much can seriously damage the liver; many cold and pain tablets already contain paracetamol; take extra care with liver disease or regular alcohol use | |
Ibuprofen | Brufen, Advil | NSAID painkiller | Pain, fever and inflammation | Can irritate the stomach and raise bleeding risk; can harm the kidneys; avoid in late pregnancy and with blood thinners unless a doctor agrees | |
Diclofenac | Voveran, Voltaren, Dynapar | NSAID painkiller | Joint and muscle pain, inflammation | Stomach bleeding, kidney and heart risks, mainly with long use; take with food | | ibuprofen
Aceclofenac | Zerodol, Hifenac | NSAID painkiller | Joint pain, back pain, inflammation | Same NSAID cautions: stomach irritation or bleeding, kidney and heart effects | | ibuprofen
Naproxen | Naprosyn | NSAID painkiller | Pain, arthritis, period pain | Stomach bleeding and kidney risks; avoid with blood thinners unless advised | | ibuprofen
Etoricoxib | Nucoxia, Arcoxia | NSAID painkiller (COX-2) | Arthritis and acute gout pain | Can raise blood pressure and affect the heart and kidneys; usually not for people with heart disease | | ibuprofen
Mefenamic acid | Meftal | NSAID painkiller | Period pain, mild pain, fever | Stomach upset and kidney risks; use for short periods | | ibuprofen
Nimesulide | Nise, Nimulid | NSAID painkiller | Pain and fever | Linked to liver injury; not for children; short use only and only if a doctor advises | | ibuprofen
Ketorolac | Ketorol | Strong NSAID painkiller | Short-term relief of severe pain | Higher risk of stomach bleeding and kidney damage; only for very short use under medical advice | | ibuprofen
Piroxicam | Dolonex | NSAID painkiller | Arthritis pain | Stomach bleeding risk, especially in older adults | | ibuprofen
Aspirin | Ecosprin, Disprin | Antiplatelet and NSAID | Preventing clots in heart and stroke patients (on medical advice), pain | Bleeding risk; not for children or teenagers with viral fever (Reye syndrome); avoid other blood thinners unless advised | |
Tramadol | Tramazac, Ultram | Opioid painkiller | Moderate to severe pain | Drowsiness, dependence and seizure risk; dangerous with alcohol and some antidepressants | |
Ibuprofen + Paracetamol | Combiflam | Combination painkiller | Pain and fever | Carries the cautions of both: stomach and kidney effects of ibuprofen, liver effects of paracetamol overdose | ibuprofen+paracetamol |
Aceclofenac + Paracetamol | Zerodol-P, Hifenac-P | Combination painkiller | Pain and inflammation | NSAID stomach, kidney and heart cautions plus the paracetamol liver caution | aceclofenac+paracetamol |
Paracetamol + Tramadol | Ultracet | Combination painkiller | Moderate pain not relieved by simple painkillers | Opioid cautions (drowsiness, dependence, seizures, alcohol) plus the paracetamol liver caution | paracetamol+tramadol |
Thiocolchicoside | Muscoril | Muscle relaxant | Painful muscle spasm | Drowsiness; not for use in pregnancy or breastfeeding | |
Methocarbamol | Robaxin | Muscle relaxant | Painful muscle spasm | Drowsiness and dizziness; avoid alcohol | |
Cetirizine | Cetzine, Okacet, Alerid | Antihistamine | Allergy, sneezing, itching, hives | Can cause drowsiness; take care with driving and alcohol | |
Levocetirizine | Levocet, Xyzal | Antihistamine | Allergy, runny nose, itching, hives | May cause drowsiness; take care with driving | |
Fexofenadine | Allegra, Fexova | Antihistamine | Allergy, hay fever, hives | Usually not drowsy; avoid taking with fruit juice | |
Loratadine | Lorfast, Claritin | Antihistamine | Allergy and hay fever | Usually not drowsy | |
Chlorpheniramine | Piriton | Antihistamine | Cold and allergy symptoms | Causes drowsiness; avoid alcohol; not for young children unless advised | |
Hydroxyzine | Atarax | Antihistamine | Itching, allergy, anxiety | Strong drowsiness; avoid driving and alcohol | |
Montelukast | Montair, Singulair | Leukotriene blocker | Asthma and allergic rhinitis | Can affect mood or sleep, report any mental health changes; not for sudden asthma attacks | |
Montelukast + Levocetirizine | Montair-LC, Montek LC | Combination allergy medicine | Allergic rhinitis and asthma | Drowsiness; mood or sleep changes | montelukast+levocetirizine |
Salbutamol | Asthalin, Ventolin | Reliever inhaler (bronchodilator) | Quick relief of wheezing and breathlessness | Can cause tremor and fast heartbeat; needing it often means asthma is not controlled, see a doctor | |
Levosalbutamol | Levolin | Reliever bronchodilator | Wheezing and breathlessness | Tremor and fast heartbeat; needing it often means see a doctor | |
Budesonide | Budecort, Pulmicort | Inhaled steroid | Preventing asthma attacks | Rinse mouth after use; not for sudden attacks | |
Budesonide + Formoterol | Foracort, Symbicort | Steroid with long-acting bronchodilator | Asthma and COPD control | Rinse mouth after use; tremor and fast heartbeat possible | budesonide+formoterol |
Ipratropium | Ipravent, Atrovent | Bronchodilator | COPD and asthma | Dry mouth; can worsen glaucoma or difficulty passing urine | |
Theophylline | Deriphyllin | Bronchodilator | Asthma and COPD | Small safety margin; blood levels are affected by several medicines; nausea and fast heartbeat can be warning signs | |
Ambroxol | Ambrodil | Mucolytic | Thick phlegm in cough | Rare allergic skin reactions | |
Bromhexine | Bisolvon | Mucolytic | Loosening phlegm | Stomach upset | |
Dextromethorphan | | Cough suppressant | Dry cough | Drowsiness; dangerous with some antidepressants; not for productive cough | |
Doxofylline | | Bronchodilator | Asthma and COPD | Nausea, headache, fast heartbeat | |
Xylometazoline | Otrivin | Nasal decongestant | Blocked nose | Do not use for more than a few days (rebound blockage) | |
Fluticasone nasal spray | Flomist | Steroid nasal spray | Allergic rhinitis | Nose dryness and nosebleeds | |
Mometasone nasal spray | Nasonex | Steroid nasal spray | Allergic rhinitis | Nose irritation and nosebleeds | |
Pantoprazole | Pantocid, Pantop, Pan 40 | Proton pump inhibitor (acid reducer) | Acidity, reflux, stomach ulcers | Long use can lower magnesium, vitamin B12 and bone strength; use the shortest course advised | |
Omeprazole | Omez, Ocid | Proton pump inhibitor | Acidity, reflux, ulcers | Long use concerns as for other acid reducers; can reduce the effect of clopidogrel | |
Esomeprazole | Nexpro, Sompraz | Proton pump inhibitor | Acidity, reflux, ulcers | Long use concerns; can reduce the effect of clopidogrel | | omeprazole
Rabeprazole | Razo, Rablet | Proton pump inhibitor | Acidity, reflux, ulcers | Long use can lower magnesium and vitamin B12 | |
Lansoprazole | Lanzol | Proton pump inhibitor | Acidity, reflux, ulcers | Long use can lower magnesium and vitamin B12 | |
Famotidine | Famocid | H2 blocker (acid reducer) | Acidity and ulcers | Needs adjusting in kidney disease; confusion in older adults is possible | |
Domperidone | Domstal, Vomistop | Anti-nausea and gut mover | Nausea, vomiting, bloating | Can affect heart rhythm; short use only; avoid with heart rhythm problems | |
Ondansetron | Emeset, Ondem | Anti-nausea | Nausea and vomiting | Constipation and headache; can affect heart rhythm with some medicines | |
Metoclopramide | Perinorm | Anti-nausea | Nausea and vomiting | Can cause restlessness and muscle spasms; short use only | |
Itopride | Ganaton | Gut mover | Bloating and indigestion | Usually mild; tell your doctor about other medicines | |
Pantoprazole + Domperidone | Pan-D | Acid reducer with gut mover | Acid reflux with nausea | Carries the cautions of both | pantoprazole+domperidone |
Rabeprazole + Domperidone | Razo-D, Rablet-D | Acid reducer with gut mover | Acid reflux with nausea | Carries the cautions of both | rabeprazole+domperidone |
Esomeprazole + Domperidone | Nexpro-RD | Acid reducer with gut mover | Acid reflux with nausea | Carries the cautions of both | esomeprazole+domperidone |
Sucralfate | Sucral | Ulcer protector | Stomach and duodenal ulcers | Constipation; take apart from other medicines | |
Aluminium hydroxide + Magnesium hydroxide + Simethicone | Digene, Gelusil | Antacid | Acidity, heartburn, gas | Can block absorption of other medicines (take them 2 hours apart); caution in kidney disease | |
Sodium alginate + Sodium bicarbonate + Calcium carbonate | Gaviscon | Reflux relief | Heartburn and reflux | Contains sodium; caution if on a salt-restricted diet | |
Loperamide | Imodium, Eldoper | Anti-diarrhoeal | Loose motions | Do not use with blood in stool or high fever, or for young children | |
Racecadotril | Redotil | Anti-diarrhoeal | Acute diarrhoea | Not a substitute for fluids and ORS | |
Oral rehydration salts (ORS) | Electral | Rehydration | Dehydration from diarrhoea or vomiting | Prepare exactly as the pack says; get medical care for severe dehydration, especially in infants | |
Zinc | | Mineral supplement | Diarrhoea in children (when advised) and zinc deficiency | High amounts can cause nausea and copper deficiency | |
Lactulose | Duphalac | Laxative | Constipation | Gas, bloating and cramps; takes time to work | |
Bisacodyl | Dulcolax | Stimulant laxative | Short-term constipation | Cramps; avoid long-term use | |
Ispaghula husk | Sat Isabgol, Isabgol | Fibre laxative | Constipation | Take with plenty of water; keep apart from other medicines | |
Drotaverine | Drotin, No-Spa | Antispasmodic | Stomach and period cramps | Can lower blood pressure and cause dizziness | |
Dicyclomine | | Antispasmodic | Stomach cramps and irritable bowel | Dry mouth, dizziness; avoid in glaucoma | |
Dicyclomine + Paracetamol | Cyclopam | Combination antispasmodic | Stomach cramps with pain | Carries the cautions of both | dicyclomine+paracetamol |
Hyoscine butylbromide | Buscopan | Antispasmodic | Stomach cramps | Dry mouth and fast heartbeat; avoid in glaucoma | |
Ursodeoxycholic acid | Udiliv, Ursocol | Bile acid | Gallstones and some liver conditions | Diarrhoea and nausea | |
Mesalamine | Mesacol | Anti-inflammatory for the gut | Ulcerative colitis | Kidney checks needed; tell your doctor about kidney problems | |
Rifaximin | Rifagut | Gut antibiotic | Traveller's diarrhoea, hepatic encephalopathy, IBS | Use only as prescribed | |
Probiotics (Lactobacillus / Saccharomyces) | Sporlac, Econorm | Probiotic | Diarrhoea, especially after antibiotics | Generally safe; caution if your immunity is very low | |
Albendazole | Zentel, Bandy | Anti-worm medicine | Intestinal worm infections | Avoid in pregnancy; liver effects with long courses | |
Ivermectin | Ivecop, Iverheal | Anti-parasitic | Scabies and some worm infections | Use only as prescribed; avoid in pregnancy unless a doctor decides | |
Mebendazole | Vermox | Anti-worm medicine | Intestinal worm infections | Avoid in early pregnancy | |
Tinidazole | Tiniba | Antiprotozoal antibiotic | Amoebiasis, giardiasis, some infections | Metallic taste, nausea; avoid alcohol during and after the course | |
Ornidazole | Orni, Dazolic | Antiprotozoal antibiotic | Amoebiasis, giardiasis, some infections | Nausea, dizziness; avoid alcohol during the course | |
Metronidazole | Flagyl, Metrogyl | Antibiotic | Anaerobic and parasitic infections | Metallic taste, nausea; avoid alcohol during and after the course; can raise warfarin effect | |
Metformin | Glycomet, Glucophage, Obimet | Diabetes medicine (biguanide) | Type 2 diabetes | Stomach upset; rare but serious lactic acidosis; ask a doctor before contrast scans, surgery, or with serious kidney or liver illness | |
Glimepiride | Amaryl, Glimy | Diabetes medicine (sulfonylurea) | Type 2 diabetes | Can cause low blood sugar; do not skip meals | |
Gliclazide | Diamicron, Reclide | Diabetes medicine (sulfonylurea) | Type 2 diabetes | Can cause low blood sugar; do not skip meals | |
Glipizide | Glynase | Diabetes medicine (sulfonylurea) | Type 2 diabetes | Can cause low blood sugar; do not skip meals | |
Sitagliptin | Januvia, Zita | Diabetes medicine (DPP-4 inhibitor) | Type 2 diabetes | Rare pancreatitis: report severe stomach pain | |
Vildagliptin | Galvus, Zomelis | Diabetes medicine (DPP-4 inhibitor) | Type 2 diabetes | Liver checks may be advised; report severe stomach pain | |
Teneligliptin | | Diabetes medicine (DPP-4 inhibitor) | Type 2 diabetes | Report severe stomach pain; heart rhythm cautions in some people | |
Linagliptin | Trajenta | Diabetes medicine (DPP-4 inhibitor) | Type 2 diabetes | Report severe stomach pain | |
Dapagliflozin | Forxiga, Oxra | Diabetes medicine (SGLT2 inhibitor) | Type 2 diabetes, heart failure, kidney disease | Genital infections and dehydration; rare ketoacidosis even with normal sugar, seek care if unwell with vomiting | |
Empagliflozin | Jardiance | Diabetes medicine (SGLT2 inhibitor) | Type 2 diabetes, heart failure, kidney disease | Genital infections and dehydration; rare ketoacidosis, seek care if unwell with vomiting | |
Canagliflozin | Invokana | Diabetes medicine (SGLT2 inhibitor) | Type 2 diabetes | Genital infections and dehydration; foot care is important | |
Pioglitazone | Pioz, Piozone | Diabetes medicine (glitazone) | Type 2 diabetes | Fluid retention and weight gain; avoid in heart failure | |
Voglibose | Volix, Vogli | Diabetes medicine (alpha-glucosidase inhibitor) | Sugar rise after meals | Gas and bloating; taken with the first bite of a meal | |
Acarbose | Glucobay | Diabetes medicine (alpha-glucosidase inhibitor) | Sugar rise after meals | Gas and bloating; low sugar must be treated with glucose, not table sugar | |
Insulin | Human Mixtard, Huminsulin, Insugen | Hormone | Diabetes | Risk of low blood sugar; only a doctor should change the dose; store as the pack says | |
Insulin glargine | Lantus, Basalog | Long-acting insulin | Diabetes | Risk of low blood sugar; only a doctor should change the dose | | insulin
Metformin + Glimepiride | Glycomet-GP, Amaryl-M | Combination diabetes medicine | Type 2 diabetes | Carries the cautions of both: stomach upset and low blood sugar | metformin+glimepiride |
Metformin + Sitagliptin | Janumet | Combination diabetes medicine | Type 2 diabetes | Carries the cautions of both | metformin+sitagliptin |
Metformin + Vildagliptin | Galvus Met | Combination diabetes medicine | Type 2 diabetes | Carries the cautions of both | metformin+vildagliptin |
Amlodipine | Amlokind, Norvasc, Stamlo | Blood pressure medicine (calcium channel blocker) | High blood pressure, angina | Ankle swelling, flushing, headache | |
Nifedipine | Depin, Adalat | Blood pressure medicine (calcium channel blocker) | High blood pressure, angina | Headache, flushing, ankle swelling | |
Cilnidipine | Cilacar | Blood pressure medicine (calcium channel blocker) | High blood pressure | Dizziness and ankle swelling | |
Diltiazem | Dilzem | Calcium channel blocker | Blood pressure, angina, heart rate control | Slow heartbeat; extra care with beta-blockers | |
Verapamil | Calaptin | Calcium channel blocker | Blood pressure, angina, heart rate control | Constipation, slow heartbeat; extra care with beta-blockers | |
Telmisartan | Telma, Telvas | Blood pressure medicine (ARB) | High blood pressure | Not for pregnancy; can raise potassium; kidney checks; dizziness | | losartan
Losartan | Losar, Repace | Blood pressure medicine (ARB) | High blood pressure, kidney protection in diabetes | Not for pregnancy; can raise potassium; kidney checks | |
Olmesartan | Olmezest, Olmat | Blood pressure medicine (ARB) | High blood pressure | Not for pregnancy; can raise potassium; dizziness | | losartan
Valsartan | Diovan | Blood pressure medicine (ARB) | High blood pressure, heart failure | Not for pregnancy; can raise potassium | | losartan
Irbesartan | Irovel | Blood pressure medicine (ARB) | High blood pressure | Not for pregnancy; can raise potassium | | losartan
Ramipril | Cardace, Ramace | Blood pressure medicine (ACE inhibitor) | High blood pressure, heart failure, kidney protection | Dry cough; can raise potassium; not for pregnancy; swelling of lips or face needs urgent care | | lisinopril
Enalapril | Envas | Blood pressure medicine (ACE inhibitor) | High blood pressure, heart failure | Dry cough; can raise potassium; not for pregnancy; swelling of lips or face needs urgent care | | lisinopril
Lisinopril | Listril | Blood pressure medicine (ACE inhibitor) | High blood pressure, heart failure | Dry cough; can raise potassium; not for pregnancy; swelling of lips or face needs urgent care | |
Atenolol | Aten, Tenormin | Beta-blocker | Blood pressure, angina, heart rate control | Slow heartbeat and tiredness; do not stop suddenly; can hide signs of low sugar | | metoprolol
Metoprolol | Metolar, Betaloc | Beta-blocker | Blood pressure, angina, heart failure | Slow heartbeat and tiredness; do not stop suddenly; can hide signs of low sugar | |
Bisoprolol | Concor | Beta-blocker | Blood pressure, heart failure | Slow heartbeat and tiredness; do not stop suddenly | | metoprolol
Carvedilol | Carca, Cardivas | Beta-blocker | Heart failure and blood pressure | Dizziness and slow heartbeat; do not stop suddenly | | metoprolol
Propranolol | Inderal | Beta-blocker | Blood pressure, tremor, migraine prevention | Can worsen asthma; can hide signs of low sugar; do not stop suddenly | | metoprolol
Nebivolol | Nebicard, Nebistar | Beta-blocker | High blood pressure | Slow heartbeat and tiredness | | metoprolol
Hydrochlorothiazide | | Water tablet (thiazide diuretic) | Blood pressure and swelling | Low sodium or potassium, dehydration; can raise sugar and uric acid | |
Indapamide | Natrilix | Water tablet (thiazide-like) | High blood pressure | Low sodium or potassium; dehydration | | hydrochlorothiazide
Furosemide | Lasix | Water tablet (loop diuretic) | Fluid retention, heart failure, swelling | Dehydration and low potassium; dizziness | |
Torsemide | Dytor | Water tablet (loop diuretic) | Fluid retention, heart failure | Dehydration and low potassium | | furosemide
Spironolactone | Aldactone | Water tablet (potassium-sparing) | Heart failure, swelling, some hormonal conditions | Can raise potassium, especially with ACE inhibitors or ARBs | |
Clonidine | Arkamin | Blood pressure medicine | High blood pressure | Drowsiness; stopping suddenly can spike blood pressure | |
Methyldopa | Aldomet | Blood pressure medicine | High blood pressure, including in pregnancy | Drowsiness; rare liver effects | |
Atorvastatin | Atorva, Lipitor, Storvas | Statin (cholesterol) | High cholesterol, heart protection | Report muscle pain or weakness; liver tests; not for pregnancy; large amounts of grapefruit juice add risk | | simvastatin
Rosuvastatin | Rosuvas, Crestor | Statin (cholesterol) | High cholesterol, heart protection | Report muscle pain or weakness; not for pregnancy | |
Simvastatin | Zocor | Statin (cholesterol) | High cholesterol | Report muscle pain or weakness; several antibiotics and antifungals raise the risk | |
Fenofibrate | | Fibrate (triglycerides) | High triglycerides | Muscle pain and gallstones; extra care with statins | |
Ezetimibe | | Cholesterol absorption blocker | High cholesterol | Generally mild; tell your doctor about other cholesterol medicines | |
Clopidogrel | Plavix, Clopitab | Antiplatelet | Preventing clots after a stent, heart attack or stroke | Bleeding risk; do not stop without your cardiologist's advice; omeprazole may reduce its effect | |
Ticagrelor | Brilinta | Antiplatelet | Preventing clots after a heart attack or stent | Bleeding risk and breathlessness; do not stop without your cardiologist's advice | |
Warfarin | Warf, Coumadin | Blood thinner | Preventing and treating clots | Needs regular INR tests; many medicines, herbs and foods change its effect; report bleeding | |
Acenocoumarol | Acitrom | Blood thinner | Preventing and treating clots | Needs regular INR tests; many medicines and foods change its effect; report bleeding | | warfarin
Rivaroxaban | Xarelto | Blood thinner (DOAC) | Stroke prevention in atrial fibrillation, clots | Bleeding risk; do not skip doses; avoid NSAIDs and aspirin unless advised | |
Apixaban | Eliquis | Blood thinner (DOAC) | Stroke prevention in atrial fibrillation, clots | Bleeding risk; do not skip doses; avoid NSAIDs and aspirin unless advised | |
Dabigatran | Pradaxa | Blood thinner (DOAC) | Stroke prevention in atrial fibrillation, clots | Bleeding risk; indigestion; avoid NSAIDs and aspirin unless advised | |
Isosorbide mononitrate | Imdur, Monotrate | Nitrate | Preventing angina | Headache and dizziness; never combine with sildenafil or tadalafil | | nitroglycerin
Isosorbide dinitrate | Sorbitrate | Nitrate | Angina | Headache and dizziness; never combine with sildenafil or tadalafil | | nitroglycerin
Nitroglycerin | Nitrocontin | Nitrate | Angina | Headache and dizziness; never combine with sildenafil or tadalafil | |
Ranolazine | Ranozex | Anti-anginal | Chronic angina | Dizziness and constipation; interacts with several medicines | |
Trimetazidine | Vastarel | Anti-anginal | Angina | Avoid in Parkinson's disease and movement disorders | |
Ivabradine | Ivabrad | Heart rate reducer | Angina and heart failure | Slow heartbeat and visual flashes | |
Digoxin | Lanoxin | Heart medicine | Heart failure and atrial fibrillation | Small safety margin; nausea, vision changes or slow pulse can mean too much | |
Amiodarone | Cordarone | Heart rhythm medicine | Serious heart rhythm problems | Affects thyroid, lungs, liver and eyes; many interactions; needs monitoring | |
Sacubitril + Valsartan | Entresto | Heart failure medicine | Heart failure | Low blood pressure, high potassium; not with ACE inhibitors; not for pregnancy | valsartan |
Telmisartan + Amlodipine | Telma-AM | Combination blood pressure medicine | High blood pressure | Carries the cautions of both | telmisartan+amlodipine |
Telmisartan + Hydrochlorothiazide | Telma-H | Combination blood pressure medicine | High blood pressure | Carries the cautions of both | telmisartan+hydrochlorothiazide |
Losartan + Hydrochlorothiazide | Losar-H | Combination blood pressure medicine | High blood pressure | Carries the cautions of both | losartan+hydrochlorothiazide |
Amlodipine + Atenolol | Amlokind-AT | Combination blood pressure medicine | High blood pressure | Carries the cautions of both | amlodipine+atenolol |
Aspirin + Atorvastatin | Ecosprin-AV | Combination heart protection | Preventing heart attack and stroke | Bleeding risk and muscle effects; carries the cautions of both | aspirin+atorvastatin |
Aspirin + Clopidogrel | Deplatt-A | Combination antiplatelet | Preventing clots after a stent or heart attack | Higher bleeding risk; do not stop without your cardiologist's advice | aspirin+clopidogrel |
Potassium chloride | Potklor | Mineral supplement | Low potassium | Too much is dangerous, especially with ACE inhibitors, ARBs or spironolactone | |
Levothyroxine | Thyronorm, Eltroxin | Thyroid hormone | Underactive thyroid | Take on an empty stomach; calcium and iron tablets reduce absorption; do not stop without advice | |
Carbimazole | Neomercazole | Anti-thyroid medicine | Overactive thyroid | Report sore throat or fever at once (rare blood problem) | |
Prednisolone | Wysolone, Omnacortil | Steroid | Inflammation, allergy, asthma, many conditions | Raises sugar and blood pressure; weakens immunity; do not stop suddenly after long use | |
Deflazacort | Defcort | Steroid | Inflammation and immune conditions | Raises sugar and blood pressure; do not stop suddenly after long use | |
Dexamethasone | Dexona | Steroid | Inflammation, allergy, some emergencies | Raises sugar and blood pressure; do not stop suddenly after long use | |
Methylprednisolone | Medrol | Steroid | Inflammation and immune conditions | Raises sugar and blood pressure; do not stop suddenly after long use | |
Alendronate | Fosamax | Bone medicine | Osteoporosis | Take upright with a full glass of water; can irritate the food pipe | |
Cholecalciferol (Vitamin D3) | Uprise-D3, Calcirol | Vitamin | Vitamin D deficiency | Too much raises calcium; follow the schedule your doctor sets | |
Calcium + Vitamin D3 | Shelcal, Calcimax | Supplement | Bone health, calcium deficiency | Constipation; can block absorption of some medicines such as levothyroxine | |
Amoxicillin | Mox, Novamox | Antibiotic (penicillin) | Chest, throat, ear and other bacterial infections | Not for penicillin allergy; diarrhoea; finish the course as advised | |
Amoxicillin + Clavulanic acid | Augmentin, Clavam | Antibiotic | Bacterial infections | Not for penicillin allergy; diarrhoea and stomach upset; take with food | amoxicillin+clavulanic acid |
Azithromycin | Azithral, Azee, Zithromax | Antibiotic (macrolide) | Chest, throat and some other infections | Nausea and diarrhoea; can affect heart rhythm | |
Clarithromycin | Claribid | Antibiotic (macrolide) | Chest infections, H. pylori | Many medicine interactions; can affect heart rhythm | |
Cefixime | Taxim-O, Zifi | Antibiotic (cephalosporin) | Typhoid, urinary, throat and other infections | Diarrhoea; caution with penicillin allergy | |
Cefpodoxime | Cepodem | Antibiotic (cephalosporin) | Respiratory, throat and urinary infections | Diarrhoea; caution with penicillin allergy | |
Cefuroxime | Zocef, Ceftum | Antibiotic (cephalosporin) | Respiratory, skin and urinary infections | Diarrhoea; take with food; caution with penicillin allergy | |
Ceftriaxone | Monocef | Antibiotic (injection) | Serious bacterial infections | Given by injection by a healthcare professional; caution with penicillin allergy | |
Cephalexin | Sporidex | Antibiotic (cephalosporin) | Skin, throat and urinary infections | Diarrhoea; caution with penicillin allergy | |
Ciprofloxacin | Ciplox, Cifran | Antibiotic (fluoroquinolone) | Urinary, gut and other infections | Tendon pain, nerve effects, sun sensitivity; avoid with dairy or antacids at the same time | |
Levofloxacin | Levoflox | Antibiotic (fluoroquinolone) | Chest, urinary and other infections | Tendon pain, nerve effects and mood changes; avoid with antacids at the same time | | ciprofloxacin
Ofloxacin | Zanocin, Oflox | Antibiotic (fluoroquinolone) | Urinary, gut and other infections | Tendon pain and nerve effects; avoid with antacids at the same time | | ciprofloxacin
Moxifloxacin | Avelox | Antibiotic (fluoroquinolone) | Chest and other infections | Tendon pain, nerve effects, heart rhythm effects | | ciprofloxacin
Doxycycline | Doxy 1, Doxt-SL | Antibiotic (tetracycline) | Acne, chest infections, scrub typhus, malaria prevention | Sun sensitivity; take upright with water; avoid with antacids, iron or calcium; not for pregnancy or young children | |
Nitrofurantoin | Niftran | Urinary antibiotic | Urinary tract infection | Nausea; avoid in kidney disease; take with food | |
Trimethoprim-sulfamethoxazole | Septran, Bactrim | Antibiotic | Urinary and other infections | Rash can be serious; can raise potassium | |
Clindamycin | Dalacin | Antibiotic | Skin, bone and dental infections | Severe diarrhoea needs urgent medical review | |
Linezolid | Linospan, Zyvox | Antibiotic | Resistant infections | Dangerous with some antidepressants; blood effects with long courses | |
Rifampicin | Rimactane, R-Cinex | Anti-TB antibiotic | Tuberculosis | Take only under medical supervision; turns urine orange; liver effects; weakens many medicines including contraceptive pills and warfarin | |
Isoniazid | Isonex | Anti-TB antibiotic | Tuberculosis | Take only under medical supervision; liver effects and nerve irritation | |
Pyrazinamide | | Anti-TB antibiotic | Tuberculosis | Take only under medical supervision; liver effects and high uric acid | |
Ethambutol | Myambutol | Anti-TB antibiotic | Tuberculosis | Take only under medical supervision; report any change in vision | |
Fluconazole | Zocon, Forcan | Antifungal | Fungal infections such as thrush | Liver effects; interacts with many medicines | |
Itraconazole | Sporanox, Canditral | Antifungal | Fungal infections of skin, nails and body | Take with food; liver effects; avoid in heart failure | |
Terbinafine | Lamisil, Terbicip | Antifungal | Fungal infections of skin and nails | Liver effects; report persistent nausea or yellow eyes | |
Clotrimazole | Candid | Antifungal | Skin and vaginal fungal infections | Local irritation | |
Ketoconazole | Nizral | Antifungal | Fungal skin infections and dandruff (shampoo) | Tablets can harm the liver; shampoo is generally safe | |
Griseofulvin | Grisovin | Antifungal | Fungal infections of skin, hair and nails | Not for pregnancy; liver effects; sun sensitivity | |
Acyclovir | Zovirax, Acivir | Antiviral | Herpes and chickenpox | Drink plenty of fluids; kidney caution | |
Valacyclovir | Valtrex | Antiviral | Herpes and shingles | Kidney caution; drink plenty of fluids | | acyclovir
Oseltamivir | Fluvir, Tamiflu | Antiviral | Influenza | Nausea and vomiting; best started early as advised | |
Chloroquine | Lariago, Resochin | Antimalarial | Malaria caused by vivax | Can affect vision and heart rhythm; take with food | |
Hydroxychloroquine | HCQS, Plaquenil | Antimalarial and immune medicine | Lupus, rheumatoid arthritis, malaria | Needs regular eye checks with long use; heart rhythm effects | |
Artemether + Lumefantrine | Lumerax, Coartem | Antimalarial | Falciparum malaria | Take with fatty food; heart rhythm cautions | |
Primaquine | | Antimalarial | Preventing relapse of vivax malaria | Can cause blood breakdown in G6PD deficiency; test first | |
Gabapentin | Gabapin, Neurontin | Nerve pain and anti-seizure medicine | Nerve pain, seizures | Drowsiness and dizziness; avoid alcohol; do not stop suddenly | |
Pregabalin | Lyrica, Pregalin | Nerve pain and anti-seizure medicine | Nerve pain, fibromyalgia, seizures | Drowsiness, dizziness, weight gain; avoid alcohol; do not stop suddenly | |
Duloxetine | Cymbalta, Duzela | Antidepressant (SNRI) | Depression, anxiety, nerve pain | Nausea and sleep changes; do not stop suddenly; dangerous with some medicines | | ssris
Amitriptyline | Tryptomer | Antidepressant (tricyclic) | Depression, nerve pain, migraine prevention | Drowsiness, dry mouth and heart rhythm effects; dangerous in overdose | |
Nortriptyline | Sensival | Antidepressant (tricyclic) | Depression and nerve pain | Drowsiness, dry mouth and heart rhythm effects | |
Escitalopram | Nexito, Cipralex | Antidepressant (SSRI) | Depression and anxiety | Takes weeks to work; do not stop suddenly; extra bleeding risk with NSAIDs and blood thinners | | ssris
Sertraline | Serta, Zoloft | Antidepressant (SSRI) | Depression, anxiety, OCD | Takes weeks to work; do not stop suddenly; extra bleeding risk with NSAIDs and blood thinners | | ssris
Fluoxetine | Fludac, Prozac | Antidepressant (SSRI) | Depression, anxiety, OCD | Takes weeks to work; do not stop suddenly; many interactions | | ssris
Paroxetine | Paxil | Antidepressant (SSRI) | Depression and anxiety | Takes weeks to work; withdrawal symptoms if stopped suddenly; not advised in pregnancy | | ssris
Venlafaxine | Veniz | Antidepressant (SNRI) | Depression and anxiety | Can raise blood pressure; withdrawal symptoms if stopped suddenly | | ssris
Mirtazapine | Mirtaz | Antidepressant | Depression, poor sleep and appetite | Drowsiness and weight gain | |
Alprazolam | Alprax, Xanax | Benzodiazepine | Short-term anxiety and panic | Drowsiness, dependence; dangerous with alcohol and opioids; do not stop suddenly | |
Clonazepam | Rivotril, Clonotril | Benzodiazepine | Seizures and panic disorder | Drowsiness, dependence; dangerous with alcohol and opioids; do not stop suddenly | | alprazolam
Lorazepam | Ativan | Benzodiazepine | Anxiety, sleep and seizures | Drowsiness, dependence; dangerous with alcohol and opioids | | alprazolam
Diazepam | Valium, Calmpose | Benzodiazepine | Anxiety, muscle spasm and seizures | Drowsiness, dependence; dangerous with alcohol and opioids | | alprazolam
Zolpidem | Zolfresh, Ambien | Sleep medicine | Short-term insomnia | Drowsiness and sleep-walking; do not drive after taking; avoid alcohol | |
Melatonin | Meloset | Sleep hormone | Sleep problems | Daytime drowsiness | |
Levetiracetam | Levipil, Keppra | Anti-seizure medicine | Epilepsy | Mood changes and irritability; do not stop suddenly | |
Sodium valproate | Encorate, Valparin, Epilex | Anti-seizure medicine | Epilepsy, bipolar disorder, migraine prevention | Harmful in pregnancy; liver effects; weight gain; do not stop suddenly | |
Carbamazepine | Tegretol, Zen | Anti-seizure medicine | Epilepsy, nerve pain | Rare serious rash (more in some Asian ancestries); many interactions; dizziness | |
Phenytoin | Eptoin, Dilantin | Anti-seizure medicine | Epilepsy | Gum overgrowth; narrow safety margin; many interactions | |
Oxcarbazepine | Oxetol, Trileptal | Anti-seizure medicine | Epilepsy | Low sodium and dizziness; can weaken contraceptive pills | |
Lamotrigine | Lamitor, Lamictal | Anti-seizure and mood medicine | Epilepsy and bipolar disorder | Stop and seek care at once if a rash appears; follow the slow start schedule | |
Topiramate | Topamax, Topirol | Anti-seizure medicine | Epilepsy and migraine prevention | Tingling, weight loss, kidney stones; harmful in pregnancy | |
Clobazam | Frisium, Lobazam | Benzodiazepine | Seizures | Drowsiness and dependence | | alprazolam
Olanzapine | Oleanz, Zyprexa | Antipsychotic | Schizophrenia and bipolar disorder | Weight gain, high sugar, drowsiness | |
Risperidone | Risdone, Sizodon | Antipsychotic | Schizophrenia and bipolar disorder | Drowsiness, weight gain, movement side effects | |
Quetiapine | Qutipin, Seroquel | Antipsychotic | Schizophrenia, bipolar disorder | Drowsiness, weight gain, low blood pressure | |
Aripiprazole | Arip, Abilify | Antipsychotic | Schizophrenia, bipolar disorder | Restlessness, nausea and sleep changes | |
Haloperidol | Serenace, Haldol | Antipsychotic | Psychosis and agitation | Stiffness and restlessness; heart rhythm effects | |
Lithium | Lithosun, Licab | Mood stabiliser | Bipolar disorder | Small safety margin and needs blood tests; NSAIDs and water tablets raise levels; keep fluids steady | |
Sumatriptan | Suminat, Imigran | Migraine medicine (triptan) | Acute migraine | Chest tightness or tingling; not for heart disease or uncontrolled blood pressure | | triptans
Rizatriptan | Rizact | Migraine medicine (triptan) | Acute migraine | Chest tightness or tingling; not for heart disease or uncontrolled blood pressure | | triptans
Flunarizine | Flunarin, Sibelium | Migraine prevention | Migraine prevention and vertigo | Drowsiness, weight gain, low mood; avoid in depression or Parkinson's | |
Betahistine | Vertin | Vertigo medicine | Vertigo and Meniere's disease | Stomach upset; caution with asthma or ulcers | |
Cinnarizine | Stugeron | Vertigo and motion sickness medicine | Vertigo and motion sickness | Drowsiness; avoid in Parkinson's | |
Donepezil | Donep, Aricept | Dementia medicine | Alzheimer's disease | Nausea, slow heartbeat, vivid dreams | |
Memantine | Admenta, Ebixa | Dementia medicine | Alzheimer's disease | Dizziness and confusion | |
Levodopa + Carbidopa | Syndopa, Sinemet | Parkinson's medicine | Parkinson's disease | Nausea and dizziness; do not stop suddenly; protein-rich meals can reduce effect | levodopa+carbidopa |
Methylcobalamin | Methycobal, Mecobal | Vitamin B12 | B12 deficiency and nerve symptoms | Generally safe | |
Tamsulosin | Urimax, Flomax | Prostate medicine (alpha blocker) | Difficulty passing urine from enlarged prostate | Dizziness on standing; eye surgery surprise (tell your eye surgeon) | |
Finasteride | Finast, Proscar | Prostate and hair medicine | Enlarged prostate, male hair loss | Sexual side effects; women who may be pregnant must not handle crushed tablets | |
Dutasteride | Dutas, Avodart | Prostate medicine | Enlarged prostate | Sexual side effects; women who may be pregnant must not handle capsules | |
Tadalafil | Cialis, Tadacip | Erectile dysfunction and prostate medicine | Erectile dysfunction, enlarged prostate | Never with nitrates; headache, flushing; seek care for an erection lasting over 4 hours | | sildenafil
Sildenafil | Viagra, Manforce | Erectile dysfunction medicine | Erectile dysfunction, pulmonary hypertension | Never with nitrates; headache, flushing; seek care for an erection lasting over 4 hours | |
Oxybutynin | Cystran | Bladder medicine | Overactive bladder | Dry mouth, constipation, confusion in older adults | |
Solifenacin | Soli, Vesicare | Bladder medicine | Overactive bladder | Dry mouth and constipation | |
Norethisterone | Primolut N, Regestrone | Hormone | Period problems, delaying periods | Not for use with a history of clots; spotting | |
Dydrogesterone | Duphaston | Hormone | Period problems, threatened miscarriage (as advised) | Use only as prescribed | |
Tranexamic acid | Pause, Tranexa | Anti-bleeding medicine | Heavy periods and bleeding | Avoid with a history of clots | |
Folic acid | Folvite | Vitamin B9 | Pregnancy planning, anaemia | Generally safe | |
Ferrous ascorbate + Folic acid | Orofer-XT, Autrin | Iron supplement | Iron-deficiency anaemia | Dark stools and constipation; take apart from calcium and tea | ferrous ascorbate+folic acid |
Combined oral contraceptive pills | Mala-D, Novelon | Hormonal contraception | Preventing pregnancy | Not for people with clot history or migraine with aura; smokers over 35 should avoid; some medicines weaken them | | oral contraceptives
Levonorgestrel emergency pill | i-Pill, Unwanted 72 | Emergency contraceptive | Prevent pregnancy after unprotected sex | Works best as early as possible; not for regular use; period changes | |
Allopurinol | Zyloric | Gout medicine | Preventing gout attacks | Do not start during an acute attack; rare serious rash | |
Febuxostat | Febutaz, Uloric | Gout medicine | Preventing gout attacks | Heart risk in people with heart disease; do not start during an acute attack | |
Colchicine | Zycolchin | Gout medicine | Acute gout attacks | Diarrhoea and stomach upset; narrow safety margin | |
Methotrexate | Folitrax | Immune-suppressing medicine | Rheumatoid arthritis, psoriasis, some cancers | Taken once WEEKLY for arthritis; liver and blood effects; not for pregnancy; many interactions | |
Sulfasalazine | Saaz | Anti-inflammatory | Ulcerative colitis, rheumatoid arthritis | Nausea and rash; sulfa allergy caution | |
Leflunomide | Lefno, Arava | Immune-suppressing medicine | Rheumatoid arthritis | Liver effects; not for pregnancy | |
Azathioprine | Imuran | Immune-suppressing medicine | Transplants and autoimmune diseases | Blood and liver effects; regular tests; avoid with allopurinol unless advised | |
Betamethasone cream | Betnovate | Steroid skin cream | Eczema and itchy skin conditions | Thin skin with long use; not for the face unless advised | |
Clobetasol | Tenovate | Strong steroid skin cream | Severe eczema and psoriasis | Strong: thin skin with long use; not for the face or children unless advised | |
Mupirocin | T-Bact, Bactroban | Antibiotic ointment | Skin infections such as impetigo | Local irritation; do not use for long | |
Fusidic acid | Fucidin | Antibiotic cream | Skin infections | Local irritation; do not use for long | |
Permethrin | Scabper | Anti-scabies cream | Scabies and lice | Apply as directed to the whole body; itching can last a few weeks | |
Silver sulfadiazine | Silverex | Burn cream | Burns | Sulfa allergy caution; not for use near the eyes | |
Povidone-iodine | Betadine | Antiseptic | Cleaning wounds | Not for thyroid disease or iodine allergy; avoid on deep wounds | |
Adapalene | Differin | Acne gel | Acne | Dryness and sun sensitivity; not for pregnancy | |
Clindamycin gel | Clindac-A | Acne gel | Acne | Local irritation | |
Benzoyl peroxide | Benzac | Acne gel | Acne | Dryness, bleaching of fabrics | |
Minoxidil | Tugain, Mintop | Hair regrowth | Hair loss | Scalp irritation; unwanted hair growth | |
Isotretinoin | Sotret, Acnotin | Acne medicine (retinoid) | Severe acne | Must not be used in pregnancy; dry skin and lips; liver and cholesterol tests | |
Vitamin B complex | Becosules, Neurobion | Vitamin supplement | Vitamin B deficiency | Generally safe | |
Vitamin C | Limcee | Vitamin | Vitamin C deficiency | Large amounts can cause stomach upset and kidney stones | |
Multivitamin | Supradyn | Supplement | Nutritional gaps | Do not take with other supplements containing the same vitamins | |
Omega-3 fatty acids | Maxepa | Supplement | High triglycerides, heart health | May increase bleeding risk with blood thinners | |
Olopatadine eye drops | Olopat | Anti-allergy eye drops | Allergic conjunctivitis | Stinging; remove contact lenses first | |
Moxifloxacin eye drops | Moxicip | Antibiotic eye drops | Bacterial eye infection | Do not use for long; remove contact lenses first | |
Carboxymethylcellulose eye drops | Refresh Tears | Lubricating eye drops | Dry eyes | Generally safe | |
Ivermectin + Albendazole | | Anti-parasitic combination | Mixed worm infections | Use only as prescribed; avoid in pregnancy | ivermectin+albendazole |
""".strip()


@dataclass(frozen=True)
class MedicineInfo:
    generic_name: str
    brands: tuple[str, ...]
    drug_class: str
    used_for: str
    cautions: str
    components: tuple[str, ...]  # generic names inside a combination tablet
    interaction_group: str  # name used in corpus.py when the generic itself isn't listed there


def _parse() -> tuple[MedicineInfo, ...]:
    items: list[MedicineInfo] = []
    for line in _RAW.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("|")]  # no field contains a pipe
        while len(parts) < 7:
            parts.append("")
        name, brands, klass, used, cautions, comps, group = parts[:7]
        items.append(
            MedicineInfo(
                generic_name=name,
                brands=tuple(b.strip() for b in brands.split(",") if b.strip()),
                drug_class=klass,
                used_for=used,
                cautions=cautions,
                components=tuple(c.strip().lower() for c in comps.split("+") if c.strip()),
                interaction_group=group.lower(),
            )
        )
    return tuple(items)


MEDICINES: tuple[MedicineInfo, ...] = _parse()


def _norm(text: str) -> str:
    return " ".join(text.lower().replace("-", " ").split())


def _build_index() -> dict[str, MedicineInfo]:
    index: dict[str, MedicineInfo] = {}
    for med in MEDICINES:
        for name in (med.generic_name, *med.brands):
            index.setdefault(_norm(name), med)  # first entry wins on duplicates
    return index


_INDEX = _build_index()


def find_medicine(name: str) -> MedicineInfo | None:
    """Exact (case/hyphen-insensitive) match on generic or brand name. No guessing."""
    return _INDEX.get(_norm(name))
