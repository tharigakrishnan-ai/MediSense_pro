from flask import Flask, render_template, request, redirect, session, jsonify
import pickle, numpy as np, json, re

app = Flask(__name__)
app.secret_key = "medisense_v3_2024"
users = {}
model = pickle.load(open("model.pkl", "rb"))

# ═══════════════════════════════════════════════════════════════
# 100+ DISEASE DATABASE
# ═══════════════════════════════════════════════════════════════
DISEASE_DB = {
    # ── RESPIRATORY ──────────────────────────────────────────
    "COVID-19":          {"cat":"Respiratory","emoji":"🦠","severity":"High","specialist":"Pulmonologist","medicine":"Paracetamol, Antiviral (per doctor)","diet":"High protein, zinc-rich, hydration","precautions":"Isolate, monitor O2, N95 mask","symptoms":["fever","cough","fatigue","breathlessness","loss of smell","headache","sore throat"]},
    "Influenza (Flu)":   {"cat":"Respiratory","emoji":"🤧","severity":"Low","specialist":"General Physician","medicine":"Paracetamol, Oseltamivir","diet":"Warm soups, vitamin C, ginger tea","precautions":"Rest, fluids, avoid crowds","symptoms":["fever","cough","body ache","fatigue","headache","chills","runny nose"]},
    "Asthma":            {"cat":"Respiratory","emoji":"💨","severity":"Medium","specialist":"Pulmonologist","medicine":"Salbutamol inhaler, Corticosteroids","diet":"Anti-inflammatory: ginger, turmeric, apples","precautions":"Avoid triggers, carry inhaler always","symptoms":["wheezing","chest tightness","cough","breathlessness","shortness of breath"]},
    "Bronchitis":        {"cat":"Respiratory","emoji":"🫁","severity":"Low","specialist":"Pulmonologist","medicine":"Expectorants, Bronchodilators","diet":"Honey-ginger tea, warm broths","precautions":"Avoid smoke/dust, use humidifier","symptoms":["persistent cough","mucus","fatigue","chest discomfort","mild fever"]},
    "Pneumonia":         {"cat":"Respiratory","emoji":"🫁","severity":"High","specialist":"Pulmonologist","medicine":"Antibiotics (Amoxicillin/Azithromycin)","diet":"Fluids, soft foods, vitamin C","precautions":"Complete antibiotic course, rest","symptoms":["high fever","cough with phlegm","chest pain","breathlessness","chills","confusion"]},
    "Tuberculosis (TB)": {"cat":"Respiratory","emoji":"🫁","severity":"High","specialist":"Pulmonologist","medicine":"DOTS therapy (Rifampicin, Isoniazid)","diet":"High protein, calorie dense","precautions":"Complete 6-month course, wear mask","symptoms":["persistent cough >3wks","blood in sputum","night sweats","weight loss","fever","fatigue"]},
    "Sinusitis":         {"cat":"Respiratory","emoji":"👃","severity":"Low","specialist":"ENT Specialist","medicine":"Decongestants, Saline nasal spray","diet":"Warm fluids, avoid dairy","precautions":"Steam inhalation, avoid cold air","symptoms":["facial pain","nasal congestion","headache","post-nasal drip","loss of smell","thick mucus"]},
    "Tonsillitis":       {"cat":"Respiratory","emoji":"👅","severity":"Low","specialist":"ENT Specialist","medicine":"Antibiotics, Paracetamol","diet":"Cold drinks, ice cream, soft food","precautions":"Gargling with warm salt water","symptoms":["sore throat","difficulty swallowing","swollen tonsils","fever","bad breath","swollen neck glands"]},
    "COPD":              {"cat":"Respiratory","emoji":"💨","severity":"High","specialist":"Pulmonologist","medicine":"Long-acting bronchodilators, Steroids","diet":"High calorie, small frequent meals","precautions":"Quit smoking, pulmonary rehab","symptoms":["chronic cough","breathlessness","wheezing","frequent chest infections","blue lips"]},
    "Pleuritis":         {"cat":"Respiratory","emoji":"🫁","severity":"Medium","specialist":"Pulmonologist","medicine":"NSAIDs, treat underlying cause","diet":"Anti-inflammatory foods","precautions":"Rest, avoid deep breathing strain","symptoms":["sharp chest pain on breathing","shortness of breath","cough","fever"]},

    # ── CARDIAC & VASCULAR ────────────────────────────────────
    "Heart Disease":     {"cat":"Cardiac","emoji":"❤️","severity":"High","specialist":"Cardiologist","medicine":"Aspirin, Beta-blockers, Statins","diet":"Oats, fish, leafy greens, nuts","precautions":"No smoking, limit salt, manage stress","symptoms":["chest pain","chest tightness","shortness of breath","fatigue","dizziness","palpitations","sweating"]},
    "Hypertension":      {"cat":"Cardiac","emoji":"💉","severity":"Medium","specialist":"Cardiologist","medicine":"Amlodipine, Losartan, Atenolol","diet":"DASH diet: fruits, veg, low-fat dairy","precautions":"Low sodium, no alcohol, exercise","symptoms":["headache","dizziness","blurred vision","nosebleed","chest pain","shortness of breath"]},
    "Arrhythmia":        {"cat":"Cardiac","emoji":"💓","severity":"High","specialist":"Cardiologist","medicine":"Antiarrhythmics, Beta-blockers","diet":"Low caffeine, no alcohol","precautions":"Regular ECG, avoid stimulants","symptoms":["palpitations","irregular heartbeat","dizziness","fainting","shortness of breath","chest pain"]},
    "Heart Failure":     {"cat":"Cardiac","emoji":"💔","severity":"High","specialist":"Cardiologist","medicine":"ACE inhibitors, Diuretics, Beta-blockers","diet":"Low sodium, fluid restriction","precautions":"Daily weight monitoring, no smoking","symptoms":["breathlessness","leg swelling","fatigue","reduced exercise tolerance","persistent cough","rapid weight gain"]},
    "Peripheral Artery Disease":{"cat":"Cardiac","emoji":"🦵","severity":"Medium","specialist":"Vascular Surgeon","medicine":"Statins, Antiplatelet therapy","diet":"Low fat, high fiber, quit smoking","precautions":"Exercise programme, wound care","symptoms":["leg pain while walking","cold feet","weak pulse in legs","sores that won't heal","numbness in legs"]},
    "DVT":               {"cat":"Cardiac","emoji":"🦵","severity":"High","specialist":"Hematologist","medicine":"Anticoagulants (Heparin, Warfarin)","diet":"Stay hydrated, avoid prolonged sitting","precautions":"Compression stockings, walk regularly","symptoms":["leg swelling","leg pain","red warm skin on leg","visible veins"]},

    # ── METABOLIC ─────────────────────────────────────────────
    "Diabetes Type 1":   {"cat":"Metabolic","emoji":"🩸","severity":"High","specialist":"Endocrinologist","medicine":"Insulin therapy","diet":"Low GI, carb counting, no sugar","precautions":"Monitor blood sugar daily","symptoms":["extreme thirst","frequent urination","weight loss","blurred vision","fatigue","fruity breath"]},
    "Diabetes Type 2":   {"cat":"Metabolic","emoji":"🩸","severity":"Medium","specialist":"Endocrinologist","medicine":"Metformin, Insulin if needed","diet":"Low GI foods, whole grains","precautions":"Monitor sugar, daily exercise","symptoms":["thirst","fatigue","frequent urination","slow healing","blurred vision","tingling feet"]},
    "Hypoglycemia":      {"cat":"Metabolic","emoji":"🍬","severity":"High","specialist":"Endocrinologist","medicine":"Glucose tablets, glucagon injection","diet":"Regular meals, complex carbs","precautions":"Never skip meals, carry glucose","symptoms":["shaking","sweating","confusion","rapid heartbeat","hunger","pale skin","dizziness"]},
    "Hypothyroidism":    {"cat":"Metabolic","emoji":"🦋","severity":"Medium","specialist":"Endocrinologist","medicine":"Levothyroxine","diet":"Selenium-rich: eggs, brazil nuts","precautions":"Regular TSH testing, consistent medication","symptoms":["fatigue","weight gain","cold intolerance","dry skin","hair loss","depression","constipation"]},
    "Hyperthyroidism":   {"cat":"Metabolic","emoji":"🦋","severity":"Medium","specialist":"Endocrinologist","medicine":"Methimazole, Propylthiouracil","diet":"Avoid iodine-rich foods","precautions":"Regular monitoring, stress management","symptoms":["weight loss","rapid heartbeat","sweating","anxiety","tremor","bulging eyes","heat intolerance"]},
    "Obesity":           {"cat":"Metabolic","emoji":"⚖️","severity":"Medium","specialist":"Endocrinologist","medicine":"Orlistat (if prescribed)","diet":"Calorie deficit, whole foods, high protein","precautions":"Regular exercise, sleep 7-8 hrs","symptoms":["excess body fat","breathlessness","joint pain","sleep apnea","low energy","sweating"]},
    "Gout":              {"cat":"Metabolic","emoji":"🦶","severity":"Medium","specialist":"Rheumatologist","medicine":"Colchicine, Allopurinol","diet":"Avoid red meat, alcohol, seafood","precautions":"Stay hydrated, avoid purine foods","symptoms":["sudden joint pain (big toe)","swelling","redness","warmth","intense pain at night"]},
    "Cushing Syndrome":  {"cat":"Metabolic","emoji":"🫀","severity":"Medium","specialist":"Endocrinologist","medicine":"Treat underlying cause, Ketoconazole","diet":"Low sodium, high calcium, high protein","precautions":"Regular monitoring, reduce steroids","symptoms":["weight gain (face/torso)","purple stretch marks","high BP","high sugar","weak muscles","bruising easily"]},
    "Addison Disease":   {"cat":"Metabolic","emoji":"🫀","severity":"High","specialist":"Endocrinologist","medicine":"Hydrocortisone, Fludrocortisone","diet":"High sodium, adequate fluid","precautions":"Wear medical alert bracelet","symptoms":["fatigue","weight loss","darkened skin","low BP","nausea","salt craving","dizziness"]},

    # ── GASTROINTESTINAL ──────────────────────────────────────
    "Gastroenteritis":   {"cat":"Gastrointestinal","emoji":"🤢","severity":"Low","specialist":"Gastroenterologist","medicine":"ORS, Ondansetron, Probiotics","diet":"BRAT: banana, rice, applesauce, toast","precautions":"Handwashing, avoid outside food","symptoms":["nausea","vomiting","diarrhea","stomach cramps","fever","dehydration"]},
    "GERD":              {"cat":"Gastrointestinal","emoji":"🔥","severity":"Low","specialist":"Gastroenterologist","medicine":"PPIs (Omeprazole), Antacids","diet":"Avoid spicy, fatty food, caffeine","precautions":"Eat small meals, don't lie after eating","symptoms":["heartburn","acid reflux","chest pain","regurgitation","sour taste","difficulty swallowing"]},
    "Peptic Ulcer":      {"cat":"Gastrointestinal","emoji":"🔥","severity":"Medium","specialist":"Gastroenterologist","medicine":"PPIs, Antibiotics for H. pylori","diet":"Bland food, no spicy/alcohol","precautions":"No NSAIDs, manage stress","symptoms":["burning stomach pain","nausea","bloating","heartburn","dark stools","vomiting blood"]},
    "Irritable Bowel Syndrome":{"cat":"Gastrointestinal","emoji":"🫃","severity":"Low","specialist":"Gastroenterologist","medicine":"Antispasmodics, Low-FODMAP diet","diet":"Low-FODMAP, high fiber","precautions":"Stress management, regular meals","symptoms":["abdominal pain","bloating","diarrhea","constipation","gas","mucus in stool"]},
    "Crohn Disease":     {"cat":"Gastrointestinal","emoji":"🫃","severity":"High","specialist":"Gastroenterologist","medicine":"Mesalamine, Immunosuppressants","diet":"Low fiber during flare, high nutrition","precautions":"Avoid NSAIDs, monitor nutrition","symptoms":["diarrhea","abdominal pain","weight loss","fatigue","blood in stool","fever","joint pain"]},
    "Ulcerative Colitis":{"cat":"Gastrointestinal","emoji":"🫃","severity":"High","specialist":"Gastroenterologist","medicine":"Mesalamine, Steroids","diet":"Soft foods during flare","precautions":"Regular colonoscopy, stress reduction","symptoms":["bloody diarrhea","urgency","abdominal cramps","rectal pain","weight loss","fatigue"]},
    "Appendicitis":      {"cat":"Gastrointestinal","emoji":"⚡","severity":"High","specialist":"General Surgeon","medicine":"Emergency surgery (appendectomy)","diet":"Post-surgery: clear liquids then soft","precautions":"SEEK EMERGENCY CARE IMMEDIATELY","symptoms":["sudden pain right lower abdomen","nausea","vomiting","fever","loss of appetite","rigid abdomen"]},
    "Gallstones":        {"cat":"Gastrointestinal","emoji":"🫶","severity":"Medium","specialist":"Gastroenterologist","medicine":"Ursodiol, surgery if severe","diet":"Low fat, high fiber","precautions":"Avoid high-fat meals","symptoms":["upper right abdomen pain","pain after fatty meals","nausea","vomiting","jaundice","fever"]},
    "Hepatitis A":       {"cat":"Gastrointestinal","emoji":"🫀","severity":"Medium","specialist":"Gastroenterologist","medicine":"Supportive care, rest","diet":"High carb, low fat, avoid alcohol","precautions":"Vaccination, hand hygiene","symptoms":["jaundice","fatigue","nausea","abdominal pain","dark urine","pale stools","fever"]},
    "Hepatitis B":       {"cat":"Gastrointestinal","emoji":"🫀","severity":"High","specialist":"Hepatologist","medicine":"Antivirals (Tenofovir, Entecavir)","diet":"Low fat, no alcohol, balanced","precautions":"Vaccination, safe sex, avoid sharing needles","symptoms":["jaundice","fatigue","abdominal pain","dark urine","joint pain","nausea","vomiting"]},
    "Hepatitis C":       {"cat":"Gastrointestinal","emoji":"🫀","severity":"High","specialist":"Hepatologist","medicine":"Direct-acting antivirals (DAAs)","diet":"No alcohol, liver-friendly foods","precautions":"Don't share needles, safe practices","symptoms":["fatigue","nausea","jaundice","dark urine","abdominal pain","joint pain"]},
    "Liver Cirrhosis":   {"cat":"Gastrointestinal","emoji":"🫀","severity":"High","specialist":"Hepatologist","medicine":"Treat underlying cause, diuretics","diet":"Low sodium, high protein (if no encephalopathy)","precautions":"No alcohol, regular liver monitoring","symptoms":["fatigue","jaundice","leg swelling","abdominal swelling","easy bruising","confusion","itching"]},
    "Pancreatitis":      {"cat":"Gastrointestinal","emoji":"🫀","severity":"High","specialist":"Gastroenterologist","medicine":"IV fluids, pain management, antibiotics","diet":"Clear liquids initially, then low fat","precautions":"No alcohol, treat gallstones","symptoms":["severe upper abdominal pain","pain worse after eating","nausea","vomiting","fever","rapid pulse"]},
    "Celiac Disease":    {"cat":"Gastrointestinal","emoji":"🌾","severity":"Medium","specialist":"Gastroenterologist","medicine":"Strict gluten-free diet","diet":"Gluten-free: rice, corn, potatoes","precautions":"Read all food labels, avoid contamination","symptoms":["diarrhea","bloating","weight loss","fatigue","anemia","bone pain","skin rash"]},
    "Food Poisoning":    {"cat":"Gastrointestinal","emoji":"🤢","severity":"Low","specialist":"General Physician","medicine":"ORS, antiemetics if needed","diet":"Clear fluids, bland food","precautions":"Food hygiene, cook food properly","symptoms":["nausea","vomiting","diarrhea","stomach cramps","fever","weakness"]},

    # ── INFECTIOUS ────────────────────────────────────────────
    "Dengue Fever":      {"cat":"Infectious","emoji":"🦟","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Paracetamol only (NO Aspirin/Ibuprofen)","diet":"Papaya leaf juice, coconut water, fluids","precautions":"Platelet monitoring, mosquito nets","symptoms":["high fever","severe headache","pain behind eyes","joint pain","rash","nausea","easy bruising"]},
    "Malaria":           {"cat":"Infectious","emoji":"🦟","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Chloroquine, Artemisinin combination","diet":"High calorie, fruits, avoid raw food","precautions":"Mosquito nets, repellent, complete course","symptoms":["cyclical fever","chills","sweating","headache","nausea","muscle aches","jaundice"]},
    "Typhoid":           {"cat":"Infectious","emoji":"🌡️","severity":"Medium","specialist":"General Physician","medicine":"Ciprofloxacin, Azithromycin","diet":"Boiled water, soft foods, bananas","precautions":"Boiled water only, strict hygiene","symptoms":["sustained fever","weakness","abdominal pain","headache","rose spots rash","constipation or diarrhea"]},
    "Chikungunya":       {"cat":"Infectious","emoji":"🦟","severity":"Medium","specialist":"Infectious Disease Specialist","medicine":"Paracetamol, NSAIDs","diet":"Anti-inflammatory foods, fluids","precautions":"Mosquito prevention, rest","symptoms":["sudden fever","severe joint pain","rash","muscle pain","headache","fatigue"]},
    "Zika Virus":        {"cat":"Infectious","emoji":"🦟","severity":"Medium","specialist":"Infectious Disease Specialist","medicine":"Rest, fluids, Paracetamol","diet":"Fluids, nutritious food","precautions":"Mosquito prevention (esp. in pregnancy)","symptoms":["mild fever","rash","red eyes","joint pain","headache","muscle pain"]},
    "Japanese Encephalitis":{"cat":"Infectious","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"Supportive care, anticonvulsants","diet":"Nutritious, easy to digest","precautions":"Vaccination, mosquito protection","symptoms":["fever","headache","vomiting","confusion","seizures","stiff neck"]},
    "Cholera":           {"cat":"Infectious","emoji":"💧","severity":"High","specialist":"Infectious Disease Specialist","medicine":"ORS, IV fluids, Doxycycline","diet":"ORS, boiled water, bland food","precautions":"Safe water, food hygiene, vaccination","symptoms":["profuse watery diarrhea","vomiting","muscle cramps","dehydration","rapid heart rate"]},
    "Rabies":            {"cat":"Infectious","emoji":"🐕","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Post-exposure prophylaxis (PEP) - URGENT","diet":"N/A - seek emergency care","precautions":"Wash wound immediately, get PEP within 24h","symptoms":["wound site tingling","fever","headache","anxiety","confusion","hydrophobia","paralysis"]},
    "Leptospirosis":     {"cat":"Infectious","emoji":"🐀","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Doxycycline, Penicillin","diet":"Fluids, nutritious food","precautions":"Avoid flood water, wear protective gear","symptoms":["high fever","severe headache","muscle pain","red eyes","jaundice","rash","vomiting"]},
    "Measles":           {"cat":"Infectious","emoji":"🔴","severity":"High","specialist":"General Physician","medicine":"Vitamin A, supportive care","diet":"Soft nutritious food, fluids","precautions":"Isolation, vaccination (MMR)","symptoms":["fever","cough","runny nose","red eyes","white mouth spots","red rash spreading from face"]},
    "Chickenpox":        {"cat":"Infectious","emoji":"🔴","severity":"Low","specialist":"General Physician","medicine":"Acyclovir, Calamine lotion","diet":"Soft cool foods, fluids","precautions":"Isolation, no scratching","symptoms":["itchy blister rash","fever","fatigue","loss of appetite","headache"]},
    "Mumps":             {"cat":"Infectious","emoji":"🤒","severity":"Medium","specialist":"General Physician","medicine":"Supportive care, pain relief","diet":"Soft foods, avoid acidic","precautions":"Isolation, MMR vaccination","symptoms":["swollen salivary glands","fever","headache","muscle aches","fatigue","loss of appetite"]},
    "HIV/AIDS":          {"cat":"Infectious","emoji":"🎗️","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Antiretroviral therapy (ART)","diet":"High protein, antioxidants, safe food handling","precautions":"Consistent ART, safe sex, regular CD4 monitoring","symptoms":["flu-like illness initially","weight loss","night sweats","recurrent infections","swollen lymph nodes","fatigue"]},
    "Meningitis":        {"cat":"Infectious","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"IV Antibiotics/Antivirals, steroids","diet":"IV nutrition initially, then normal","precautions":"Vaccination, seek emergency care","symptoms":["severe headache","stiff neck","high fever","sensitivity to light","nausea","rash (meningococcal)","confusion"]},
    "Septicemia":        {"cat":"Infectious","emoji":"⚡","severity":"High","specialist":"Critical Care Specialist","medicine":"IV Antibiotics, vasopressors","diet":"IV nutrition","precautions":"EMERGENCY - call 108 immediately","symptoms":["high fever or low temp","rapid breathing","rapid heartbeat","confusion","low BP","pale skin"]},
    "Tetanus":           {"cat":"Infectious","emoji":"⚡","severity":"High","specialist":"Infectious Disease Specialist","medicine":"Tetanus immunoglobulin, Metronidazole","diet":"IV/tube feeding if jaw locked","precautions":"Vaccination, wound care","symptoms":["jaw stiffness","muscle spasms","difficulty swallowing","fever","sweating","rigid neck"]},

    # ── NEUROLOGICAL ─────────────────────────────────────────
    "Migraine":          {"cat":"Neurological","emoji":"🧠","severity":"Medium","specialist":"Neurologist","medicine":"Sumatriptan, Ibuprofen, Propranolol","diet":"Avoid cheese, caffeine, red wine","precautions":"Avoid bright lights, maintain sleep schedule","symptoms":["severe headache (one side)","nausea","vomiting","light sensitivity","sound sensitivity","visual aura","fatigue"]},
    "Epilepsy":          {"cat":"Neurological","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"Valproate, Levetiracetam, Carbamazepine","diet":"Ketogenic diet (some cases)","precautions":"No driving until controlled, safety precautions","symptoms":["seizures","temporary confusion","staring spells","uncontrolled movements","loss of consciousness","fear/anxiety before seizure"]},
    "Stroke":            {"cat":"Neurological","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"tPA (clot-busting), Anticoagulants","diet":"Low salt, low fat, heart-healthy","precautions":"FAST - call 108, time-critical emergency","symptoms":["sudden face drooping","arm weakness","speech difficulty","sudden severe headache","vision loss","confusion"]},
    "Parkinson Disease": {"cat":"Neurological","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"Levodopa-Carbidopa, Dopamine agonists","diet":"High fiber, protein timing with meds","precautions":"Exercise, fall prevention, speech therapy","symptoms":["tremor","slow movement","rigid muscles","impaired posture","speech changes","writing changes","balance problems"]},
    "Alzheimer Disease": {"cat":"Neurological","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"Donepezil, Memantine","diet":"Mediterranean diet, omega-3","precautions":"Cognitive exercises, structured routine","symptoms":["memory loss","confusion","getting lost","personality changes","difficulty with daily tasks","language problems"]},
    "Multiple Sclerosis":{"cat":"Neurological","emoji":"🧠","severity":"High","specialist":"Neurologist","medicine":"Interferons, Natalizumab","diet":"Low saturated fat, vitamin D, omega-3","precautions":"Avoid heat, regular physio","symptoms":["fatigue","vision problems","numbness","coordination problems","muscle weakness","bladder issues","cognitive changes"]},
    "Vertigo":           {"cat":"Neurological","emoji":"💫","severity":"Low","specialist":"Neurologist","medicine":"Betahistine, Meclizine","diet":"Low salt, adequate hydration","precautions":"Move slowly, fall prevention","symptoms":["spinning sensation","dizziness","nausea","vomiting","balance problems","tinnitus","hearing changes"]},
    "Bell Palsy":        {"cat":"Neurological","emoji":"😶","severity":"Medium","specialist":"Neurologist","medicine":"Prednisolone, Antivirals","diet":"Soft foods, eye protection","precautions":"Eye drops to prevent dryness, gentle massage","symptoms":["sudden face weakness (one side)","drooping eyelid/mouth","difficulty closing eye","drooling","loss of taste","ear pain"]},
    "Neuropathy":        {"cat":"Neurological","emoji":"⚡","severity":"Medium","specialist":"Neurologist","medicine":"Pregabalin, Duloxetine, B12","diet":"B vitamin rich foods","precautions":"Foot care, blood sugar control","symptoms":["tingling","numbness","burning pain","weakness","sensitivity to touch","balance problems"]},

    # ── MENTAL HEALTH ─────────────────────────────────────────
    "Anxiety Disorder":  {"cat":"Mental Health","emoji":"🧘","severity":"Medium","specialist":"Psychiatrist","medicine":"SSRIs, Buspirone, CBT","diet":"Omega-3, dark chocolate, green tea","precautions":"Mindfulness, limit caffeine, breathing exercises","symptoms":["excessive worry","restlessness","rapid heartbeat","sweating","trembling","shortness of breath","trouble sleeping"]},
    "Depression":        {"cat":"Mental Health","emoji":"🌧️","severity":"Medium","specialist":"Psychiatrist","medicine":"SSRIs (Fluoxetine), SNRIs, therapy","diet":"Omega-3, whole grains, leafy greens","precautions":"Regular exercise, sleep routine, social support","symptoms":["persistent sadness","loss of interest","fatigue","worthlessness","poor concentration","sleep changes","weight changes"]},
    "Bipolar Disorder":  {"cat":"Mental Health","emoji":"⚡","severity":"High","specialist":"Psychiatrist","medicine":"Lithium, Valproate, Antipsychotics","diet":"Regular meals, mood-stabilizing foods","precautions":"Regular medication, sleep routine, support network","symptoms":["extreme mood swings","mania (elevated mood)","depression episodes","impulsive behavior","reduced need for sleep"]},
    "Schizophrenia":     {"cat":"Mental Health","emoji":"🧠","severity":"High","specialist":"Psychiatrist","medicine":"Antipsychotics (Risperidone, Olanzapine)","diet":"Balanced nutrition, avoid cannabis","precautions":"Consistent medication, community support","symptoms":["hallucinations","delusions","disorganized thinking","flat affect","social withdrawal","reduced speech"]},
    "OCD":               {"cat":"Mental Health","emoji":"🔄","severity":"Medium","specialist":"Psychiatrist","medicine":"SSRIs (high dose), CBT","diet":"Balanced, avoid excessive caffeine","precautions":"ERP therapy, support groups","symptoms":["intrusive thoughts","compulsive behaviors","repetitive actions","anxiety when rituals interrupted","time-consuming routines"]},
    "PTSD":              {"cat":"Mental Health","emoji":"💭","severity":"Medium","specialist":"Psychiatrist","medicine":"SSRIs, Trauma-focused CBT","diet":"Anti-inflammatory diet, omega-3","precautions":"Avoid triggers, trauma therapy","symptoms":["flashbacks","nightmares","avoidance","hypervigilance","emotional numbness","sleep problems","irritability"]},
    "ADHD":              {"cat":"Mental Health","emoji":"⚡","severity":"Low","specialist":"Psychiatrist","medicine":"Methylphenidate, Atomoxetine","diet":"Protein-rich meals, omega-3","precautions":"Structured routine, minimize distractions","symptoms":["inattention","hyperactivity","impulsivity","forgetfulness","difficulty focusing","losing things","interrupting others"]},

    # ── MUSCULOSKELETAL ───────────────────────────────────────
    "Rheumatoid Arthritis":{"cat":"Musculoskeletal","emoji":"🦴","severity":"High","specialist":"Rheumatologist","medicine":"DMARDs (Methotrexate), Biologics","diet":"Anti-inflammatory: fish, berries, turmeric","precautions":"Exercise, joint protection, regular monitoring","symptoms":["joint pain","morning stiffness","swollen joints","fatigue","fever","symmetric joint involvement","rheumatoid nodules"]},
    "Osteoarthritis":    {"cat":"Musculoskeletal","emoji":"🦴","severity":"Medium","specialist":"Rheumatologist","medicine":"NSAIDs, Physiotherapy","diet":"Weight management, anti-inflammatory","precautions":"Low-impact exercise, weight control","symptoms":["joint pain","stiffness (worse after rest)","reduced range of motion","crepitus","swelling","bone spurs"]},
    "Osteoporosis":      {"cat":"Musculoskeletal","emoji":"🦴","severity":"Medium","specialist":"Rheumatologist","medicine":"Bisphosphonates, Calcium, Vitamin D","diet":"Calcium rich: dairy, green veg, nuts","precautions":"Fall prevention, weight-bearing exercise","symptoms":["back pain","loss of height","stooped posture","bone fractures from minor falls","no symptoms until fracture"]},
    "Fibromyalgia":      {"cat":"Musculoskeletal","emoji":"😣","severity":"Medium","specialist":"Rheumatologist","medicine":"Duloxetine, Pregabalin, low-dose amitriptyline","diet":"Anti-inflammatory, avoid processed food","precautions":"Paced exercise, stress management, sleep hygiene","symptoms":["widespread muscle pain","fatigue","sleep problems","memory issues","headaches","tender points","IBS symptoms"]},
    "Lupus":             {"cat":"Musculoskeletal","emoji":"🦋","severity":"High","specialist":"Rheumatologist","medicine":"Hydroxychloroquine, Steroids, Immunosuppressants","diet":"Anti-inflammatory, vitamin D, avoid sun","precautions":"Sun protection, regular monitoring","symptoms":["butterfly rash","joint pain","fatigue","fever","kidney problems","hair loss","mouth sores","photosensitivity"]},
    "Gout":              {"cat":"Musculoskeletal","emoji":"🦶","severity":"Medium","specialist":"Rheumatologist","medicine":"Colchicine, Allopurinol, NSAIDs","diet":"Avoid red meat, alcohol, seafood, fructose","precautions":"Stay hydrated, avoid purine-rich foods","symptoms":["sudden severe joint pain (big toe)","swelling","redness","warmth","tenderness","pain at night"]},
    "Ankylosing Spondylitis":{"cat":"Musculoskeletal","emoji":"🦴","severity":"High","specialist":"Rheumatologist","medicine":"NSAIDs, TNF inhibitors","diet":"Anti-inflammatory, calcium, vitamin D","precautions":"Posture exercises, swimming","symptoms":["chronic low back pain","morning stiffness","reduced spinal flexibility","eye inflammation","fatigue","hip pain"]},

    # ── DERMATOLOGICAL ────────────────────────────────────────
    "Psoriasis":         {"cat":"Dermatological","emoji":"🩹","severity":"Medium","specialist":"Dermatologist","medicine":"Topical corticosteroids, Methotrexate, Biologics","diet":"Anti-inflammatory, avoid alcohol","precautions":"Moisturize, avoid triggers, sun exposure cautiously","symptoms":["red scaly patches","dry skin","itching","burning","thick nails","joint pain (psoriatic arthritis)"]},
    "Eczema":            {"cat":"Dermatological","emoji":"🩹","severity":"Low","specialist":"Dermatologist","medicine":"Topical steroids, Antihistamines, Moisturizers","diet":"Avoid dairy/gluten triggers, probiotics","precautions":"Moisturize regularly, avoid triggers","symptoms":["itchy skin","red rash","dry skin","oozing","crusting","skin thickening","sleep problems"]},
    "Acne":              {"cat":"Dermatological","emoji":"😣","severity":"Low","specialist":"Dermatologist","medicine":"Benzoyl peroxide, Retinoids, Antibiotics","diet":"Low glycemic, avoid dairy","precautions":"Gentle cleansing, no picking","symptoms":["pimples","blackheads","whiteheads","cysts","nodules","scarring","oily skin"]},
    "Urticaria (Hives)": {"cat":"Dermatological","emoji":"🩹","severity":"Medium","specialist":"Dermatologist","medicine":"Antihistamines, Steroids if severe","diet":"Identify and avoid trigger foods","precautions":"Avoid triggers, carry epinephrine if severe","symptoms":["itchy raised welts","redness","swelling","burning sensation","may affect throat (seek emergency)"]},
    "Ringworm":          {"cat":"Dermatological","emoji":"🔴","severity":"Low","specialist":"Dermatologist","medicine":"Antifungal cream (Clotrimazole)","diet":"Balanced diet, vitamin D","precautions":"Don't share towels, keep skin dry","symptoms":["ring-shaped rash","itching","scaly patch","hair loss (scalp)","nail thickening"]},
    "Scabies":           {"cat":"Dermatological","emoji":"🩹","severity":"Low","specialist":"Dermatologist","medicine":"Permethrin cream, Ivermectin","diet":"Normal balanced diet","precautions":"Treat all household contacts, wash all bedding","symptoms":["intense itching (worse at night)","pimple-like rash","burrows in skin","rash between fingers","wrist rash"]},

    # ── RENAL & UROLOGICAL ────────────────────────────────────
    "Kidney Stones":     {"cat":"Renal","emoji":"🫘","severity":"High","specialist":"Urologist","medicine":"Pain relief, Alpha-blockers, surgery if large","diet":"High water intake, low salt/oxalate","precautions":"Drink 2-3L water daily, dietary changes","symptoms":["severe flank pain","blood in urine","nausea","vomiting","fever","frequent urination","pain radiating to groin"]},
    "UTI":               {"cat":"Renal","emoji":"🚿","severity":"Low","specialist":"General Physician","medicine":"Antibiotics (Nitrofurantoin, Trimethoprim)","diet":"Cranberry juice, lots of water","precautions":"Wipe front to back, stay hydrated","symptoms":["burning urination","frequent urination","cloudy urine","strong urine odor","pelvic pain","urgency","blood in urine"]},
    "CKD":               {"cat":"Renal","emoji":"🫘","severity":"High","specialist":"Nephrologist","medicine":"ACE inhibitors, manage BP and diabetes","diet":"Low potassium, low phosphorus, low protein","precautions":"Regular monitoring, avoid nephrotoxic drugs","symptoms":["fatigue","swelling in legs","shortness of breath","nausea","poor appetite","itching","muscle cramps","decreased urination"]},
    "Nephrotic Syndrome":{"cat":"Renal","emoji":"🫘","severity":"High","specialist":"Nephrologist","medicine":"Steroids, Diuretics","diet":"Low sodium, adequate protein","precautions":"Blood pressure monitoring, infection prevention","symptoms":["severe leg/eye swelling","foamy urine","weight gain","fatigue","loss of appetite","high BP"]},
    "Prostate Enlargement":{"cat":"Renal","emoji":"🫘","severity":"Medium","specialist":"Urologist","medicine":"Alpha-blockers, 5-alpha reductase inhibitors","diet":"Low fat, tomatoes, green tea","precautions":"Regular PSA testing, limit caffeine/alcohol","symptoms":["frequent urination","weak stream","incomplete bladder emptying","urgency","nocturia","difficulty starting urination"]},
    "Kidney Infection (Pyelonephritis)":{"cat":"Renal","emoji":"🫘","severity":"High","specialist":"Nephrologist","medicine":"Antibiotics (Ciprofloxacin, Cephalexin)","diet":"Lots of water, avoid caffeine","precautions":"Complete antibiotic course","symptoms":["fever","back/flank pain","nausea","vomiting","burning urination","frequent urination","cloudy urine"]},

    # ── ENDOCRINE ─────────────────────────────────────────────
    "PCOS":              {"cat":"Endocrine","emoji":"🌸","severity":"Medium","specialist":"Gynecologist","medicine":"Metformin, OCPs, Clomiphene for fertility","diet":"Low GI, low carb, anti-inflammatory","precautions":"Regular exercise, weight management, hormonal monitoring","symptoms":["irregular periods","excess hair growth","acne","weight gain","thinning hair","difficulty conceiving","dark skin patches"]},
    "Endometriosis":     {"cat":"Endocrine","emoji":"🌸","severity":"Medium","specialist":"Gynecologist","medicine":"Hormonal therapy, NSAIDs, surgery","diet":"Anti-inflammatory, low estrogen foods","precautions":"Regular gynecological checkups","symptoms":["severe menstrual pain","pelvic pain","painful sex","heavy periods","bowel/urinary problems","infertility"]},
    "Ovarian Cyst":      {"cat":"Endocrine","emoji":"🌸","severity":"Medium","specialist":"Gynecologist","medicine":"Hormonal pills, surgery if large","diet":"Anti-inflammatory diet","precautions":"Regular ultrasound monitoring","symptoms":["pelvic pain","bloating","irregular periods","painful sex","nausea","frequent urination","sudden severe pain if ruptured"]},

    # ── OPHTHALMOLOGICAL ─────────────────────────────────────
    "Glaucoma":          {"cat":"Ophthalmological","emoji":"👁️","severity":"High","specialist":"Ophthalmologist","medicine":"Eye drops (Timolol, Latanoprost), surgery","diet":"Low sodium, antioxidants","precautions":"Regular eye pressure checks, avoid straining","symptoms":["gradual peripheral vision loss","halos around lights","eye pain","redness","blurred vision","nausea"]},
    "Cataract":          {"cat":"Ophthalmological","emoji":"👁️","severity":"Medium","specialist":"Ophthalmologist","medicine":"Surgery (phacoemulsification)","diet":"Antioxidants: vitamin C, E, lutein","precautions":"UV protection, regular eye exams","symptoms":["cloudy vision","faded colors","poor night vision","halos around lights","double vision","frequent glasses changes"]},
    "Conjunctivitis":    {"cat":"Ophthalmological","emoji":"👁️","severity":"Low","specialist":"Ophthalmologist","medicine":"Antibiotic/antiviral eye drops, antihistamines","diet":"Vitamin A rich foods","precautions":"Don't touch eyes, wash hands frequently","symptoms":["red eyes","discharge","itching","burning","sensitivity to light","blurred vision","watery eyes"]},
    "Diabetic Retinopathy":{"cat":"Ophthalmological","emoji":"👁️","severity":"High","specialist":"Ophthalmologist","medicine":"Laser therapy, Anti-VEGF injections","diet":"Diabetic diet, control blood sugar","precautions":"Annual eye exams, strict blood sugar control","symptoms":["blurred vision","floaters","dark areas in vision","poor night vision","vision fluctuations","eventual blindness if untreated"]},

    # ── HEMATOLOGICAL ─────────────────────────────────────────
    "Anemia":            {"cat":"Hematological","emoji":"🩸","severity":"Medium","specialist":"Hematologist","medicine":"Iron supplements, B12 injections, treat cause","diet":"Iron-rich: red meat, spinach, legumes","precautions":"Regular blood counts","symptoms":["fatigue","pale skin","weakness","shortness of breath","dizziness","cold hands/feet","brittle nails","headache"]},
    "Leukemia":          {"cat":"Hematological","emoji":"🩸","severity":"High","specialist":"Hematologist/Oncologist","medicine":"Chemotherapy, targeted therapy, bone marrow transplant","diet":"High calorie, high protein, safe food handling","precautions":"Infection precautions, regular CBC","symptoms":["fatigue","frequent infections","easy bruising","bleeding gums","bone pain","swollen lymph nodes","night sweats","weight loss"]},
    "Thalassemia":       {"cat":"Hematological","emoji":"🩸","severity":"High","specialist":"Hematologist","medicine":"Blood transfusions, iron chelation","diet":"Low iron (transfusion-dependent), folic acid","precautions":"Regular transfusions, genetic counseling","symptoms":["severe anemia","fatigue","pale skin","jaundice","bone deformities","enlarged spleen","slow growth"]},
    "Hemophilia":        {"cat":"Hematological","emoji":"🩸","severity":"High","specialist":"Hematologist","medicine":"Clotting factor replacement","diet":"Avoid NSAIDs, vitamin K-rich foods","precautions":"Avoid injury, wear medical alert bracelet","symptoms":["excessive bleeding","easy bruising","joint bleeding","internal bleeding","prolonged bleeding from cuts","spontaneous bleeding"]},
    "Sickle Cell Disease":{"cat":"Hematological","emoji":"🩸","severity":"High","specialist":"Hematologist","medicine":"Hydroxyurea, pain management, transfusions","diet":"Folic acid, high fluid intake","precautions":"Avoid dehydration, extreme temperatures, infection","symptoms":["anemia","painful crises","swollen hands/feet","frequent infections","vision problems","delayed growth","jaundice"]},

    # ── ONCOLOGICAL ───────────────────────────────────────────
    "Lung Cancer":       {"cat":"Oncological","emoji":"🫁","severity":"High","specialist":"Oncologist","medicine":"Chemotherapy, Targeted therapy, Immunotherapy","diet":"High protein, anti-inflammatory","precautions":"Stop smoking, radon testing","symptoms":["persistent cough","blood in sputum","chest pain","hoarseness","weight loss","bone pain","headache"]},
    "Breast Cancer":     {"cat":"Oncological","emoji":"🎗️","severity":"High","specialist":"Oncologist","medicine":"Surgery, Chemotherapy, Hormone therapy","diet":"Anti-inflammatory, low fat, antioxidants","precautions":"Regular self-exam, mammography","symptoms":["lump in breast","nipple discharge","skin changes","breast shape change","nipple inversion","breast pain","armpit lump"]},
    "Colorectal Cancer": {"cat":"Oncological","emoji":"🫃","severity":"High","specialist":"Oncologist","medicine":"Surgery, Chemotherapy, Targeted therapy","diet":"High fiber, low red meat, avoid processed food","precautions":"Regular colonoscopy after 45","symptoms":["blood in stool","change in bowel habits","abdominal pain","unexplained weight loss","fatigue","iron-deficiency anemia","narrow stools"]},
    "Prostate Cancer":   {"cat":"Oncological","emoji":"🫘","severity":"High","specialist":"Oncologist","medicine":"Surgery, Radiation, Hormone therapy","diet":"Low fat, tomatoes, green tea","precautions":"Regular PSA test after 50","symptoms":["difficulty urinating","weak stream","blood in urine/semen","pelvic pain","bone pain","erectile dysfunction"]},
    "Cervical Cancer":   {"cat":"Oncological","emoji":"🌸","severity":"High","specialist":"Oncologist","medicine":"Surgery, Radiotherapy, Chemotherapy","diet":"High antioxidants, folate","precautions":"HPV vaccination, regular Pap smear","symptoms":["abnormal vaginal bleeding","pelvic pain","pain during sex","unusual discharge","back pain","leg pain (advanced)"]},

    # ── PAEDIATRIC ────────────────────────────────────────────
    "Malnutrition":      {"cat":"Paediatric","emoji":"👶","severity":"High","specialist":"Paediatrician","medicine":"Therapeutic feeding, micronutrient supplementation","diet":"High calorie, protein-rich, micronutrients","precautions":"Monitor growth, treat infections","symptoms":["weight loss","stunted growth","muscle wasting","fatigue","swollen abdomen","dry hair","poor immunity"]},
    "Hand Foot Mouth Disease":{"cat":"Paediatric","emoji":"👶","severity":"Low","specialist":"Paediatrician","medicine":"Supportive care, pain relief","diet":"Cold soft foods, fluids","precautions":"Isolation from other children, hygiene","symptoms":["fever","sores in mouth","rash on hands and feet","drooling","poor appetite","irritability"]},
    "Kawasaki Disease":  {"cat":"Paediatric","emoji":"👶","severity":"High","specialist":"Paediatrician","medicine":"IV immunoglobulin, Aspirin","diet":"Anti-inflammatory, easy to eat","precautions":"Cardiac monitoring, urgent treatment","symptoms":["prolonged fever >5 days","red eyes","strawberry tongue","rash","swollen lymph nodes","peeling hands/feet"]},
    "Croup":             {"cat":"Paediatric","emoji":"👶","severity":"Medium","specialist":"Paediatrician","medicine":"Dexamethasone, nebulized epinephrine","diet":"Cool fluids, honey for cough","precautions":"Cool mist, calm child, seek care if severe","symptoms":["barking cough","stridor","hoarseness","fever","difficulty breathing","worse at night"]},

    # ── MISCELLANEOUS ─────────────────────────────────────────
    "Heat Stroke":       {"cat":"Emergency","emoji":"🌡️","severity":"High","specialist":"Emergency Medicine","medicine":"Cooling, IV fluids, supportive care","diet":"Cool fluids, electrolytes","precautions":"EMERGENCY - call 108, cooling immediately","symptoms":["body temp >40°C","confusion","hot dry skin","rapid heartbeat","loss of consciousness","no sweating","nausea"]},
    "Anaphylaxis":       {"cat":"Emergency","emoji":"⚡","severity":"High","specialist":"Emergency Medicine","medicine":"Epinephrine injection IMMEDIATELY","diet":"Avoid known allergens","precautions":"Carry EpiPen, wear medical alert","symptoms":["sudden rash","throat swelling","breathing difficulty","rapid heartbeat","low BP","vomiting","loss of consciousness"]},
    "Dehydration":       {"cat":"Emergency","emoji":"💧","severity":"Medium","specialist":"General Physician","medicine":"ORS, IV fluids if severe","diet":"Water, electrolytes, coconut water","precautions":"Drink regularly, more in heat/illness","symptoms":["thirst","dark urine","dizziness","fatigue","dry mouth","infrequent urination","headache"]},
    "Iron Deficiency":   {"cat":"Nutritional","emoji":"🥩","severity":"Low","specialist":"General Physician","medicine":"Iron supplements, treat cause","diet":"Red meat, spinach, legumes, vitamin C","precautions":"Take iron with vitamin C, avoid tea with meals","symptoms":["fatigue","pale skin","brittle nails","hair loss","ice craving","shortness of breath","restless legs"]},
    "Vitamin D Deficiency":{"cat":"Nutritional","emoji":"☀️","severity":"Low","specialist":"General Physician","medicine":"Vitamin D3 supplements, sun exposure","diet":"Fatty fish, fortified milk, egg yolk","precautions":"15 min sun daily, supplement in winter","symptoms":["bone pain","muscle weakness","fatigue","depression","frequent illness","hair loss","back pain"]},
    "Vitamin B12 Deficiency":{"cat":"Nutritional","emoji":"💊","severity":"Medium","specialist":"General Physician","medicine":"B12 injections or high-dose oral","diet":"Meat, eggs, dairy, fortified foods","precautions":"Vegans must supplement","symptoms":["fatigue","weakness","tingling hands/feet","memory problems","balance issues","sore tongue","pale skin","depression"]},
    "Sleep Apnea":       {"cat":"Sleep","emoji":"😴","severity":"Medium","specialist":"Pulmonologist","medicine":"CPAP machine, weight loss","diet":"Weight management, avoid alcohol before bed","precautions":"Sleep on side, CPAP compliance","symptoms":["loud snoring","gasping during sleep","morning headache","daytime sleepiness","poor concentration","waking with dry mouth","irritability"]},
    "Insomnia":          {"cat":"Sleep","emoji":"😴","severity":"Low","specialist":"Psychiatrist","medicine":"CBT-I, Melatonin, Zopiclone (short-term)","diet":"Warm milk, avoid caffeine after noon","precautions":"Sleep hygiene, consistent schedule","symptoms":["difficulty falling asleep","waking at night","early morning waking","daytime fatigue","irritability","poor concentration","anxiety about sleep"]},
}

# ═══════════════════════════════════════════════════════════════
# SYMPTOM → DISEASE MAPPING (for free-text search)
# ═══════════════════════════════════════════════════════════════
def predict_from_symptoms(symptom_text):
    """Score diseases based on symptom text match"""
    text = symptom_text.lower()
    # extract words
    words = set(re.findall(r'\w+', text))
    scores = {}
    for disease, info in DISEASE_DB.items():
        score = 0
        for sym in info.get("symptoms", []):
            sym_words = set(sym.lower().split())
            if sym_words & words:
                score += len(sym_words & words)
            for w in words:
                if w in sym.lower():
                    score += 0.5
        if score > 0:
            scores[disease] = score
    if not scores:
        return "Influenza (Flu)", 0
    best = max(scores, key=scores.get)
    return best, scores[best]

# ═══════════════════════════════════════════════════════════════
# HOSPITAL DATABASE - 20 Cities × Major Diseases
# ═══════════════════════════════════════════════════════════════
CITIES = ["Chennai","Mumbai","Delhi","Bangalore","Hyderabad","Kolkata","Pune",
          "Coimbatore","Madurai","Ahmedabad","Jaipur","Lucknow","Kochi","Chandigarh",
          "Bhopal","Patna","Visakhapatnam","Nagpur","Surat","Indore"]

# Hospital templates per city - real data
CITY_HOSPITALS = {
    "Chennai": [
        {"name":"Apollo Hospitals","address":"Greams Road, Chennai - 600006","phone":"044-28290200","whatsapp":"919445540048","type":"Super Specialty","beds":700,"emergency":True,"rating":"4.9"},
        {"name":"Fortis Malar Hospital","address":"52 1st Main Road, Adyar, Chennai - 600020","phone":"044-42892222","whatsapp":"919884401234","type":"Multi Specialty","beds":180,"emergency":True,"rating":"4.8"},
        {"name":"MIOT International","address":"4/112 Mount Poonamallee Road, Chennai - 600089","phone":"044-22490000","whatsapp":"919445550089","type":"Super Specialty","beds":1000,"emergency":True,"rating":"4.7"},
        {"name":"Kauvery Hospital","address":"199 Luz Church Road, Mylapore, Chennai - 600004","phone":"044-40006000","whatsapp":"919444440006","type":"Multi Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":"Sri Ramachandra Institute","address":"1 Ramachandra Nagar, Porur, Chennai - 600116","phone":"044-45928600","whatsapp":"919445928600","type":"Teaching Hospital","beds":1500,"emergency":True,"rating":"4.8"},
        {"name":"Stanley Medical College Hospital","address":"Old Jail Road, Park Town, Chennai - 600001","phone":"044-25281201","whatsapp":None,"type":"Government","beds":1531,"emergency":True,"rating":"4.2"},
        {"name":"Vijaya Hospital","address":"180 NSK Salai, Vadapalani, Chennai - 600026","phone":"044-24801800","whatsapp":"919444801800","type":"Multi Specialty","beds":325,"emergency":True,"rating":"4.6"},
        {"name":"Global Health City","address":"439 Cheran Nagar, Perumbakkam, Chennai - 600100","phone":"044-44777000","whatsapp":"919444777000","type":"Super Specialty","beds":1000,"emergency":True,"rating":"4.8"},
        {"name":"Dr. Mohan's Diabetes Centre","address":"4 Conran Smith Road, Gopalapuram, Chennai - 600086","phone":"044-45002100","whatsapp":"919445002100","type":"Specialty Clinic","beds":50,"emergency":False,"rating":"4.9"},
        {"name":"SIMS Hospital","address":"1 Jawaharlal Nehru Salai, Chennai - 600078","phone":"044-48511111","whatsapp":"919448511111","type":"Super Specialty","beds":450,"emergency":True,"rating":"4.7"},
    ],
    "Mumbai": [
        {"name":"Kokilaben Dhirubhai Ambani Hospital","address":"Rao Saheb Achutrao Patwardhan Marg, Mumbai - 400053","phone":"022-30999999","whatsapp":"919820123456","type":"Super Specialty","beds":750,"emergency":True,"rating":"4.9"},
        {"name":"Lilavati Hospital","address":"A-791 Bandra Reclamation, Bandra W, Mumbai - 400050","phone":"022-26751000","whatsapp":"919820001000","type":"Super Specialty","beds":323,"emergency":True,"rating":"4.8"},
        {"name":"Breach Candy Hospital","address":"60-A Bhulabhai Desai Road, Mumbai - 400026","phone":"022-23667888","whatsapp":"919820067888","type":"Multi Specialty","beds":180,"emergency":True,"rating":"4.8"},
        {"name":"Hinduja Hospital","address":"Veer Savarkar Marg, Mahim, Mumbai - 400016","phone":"022-24447000","whatsapp":"919820047000","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":"KEM Hospital","address":"Acharya Donde Marg, Parel, Mumbai - 400012","phone":"022-24136000","whatsapp":None,"type":"Government Teaching","beds":1800,"emergency":True,"rating":"4.3"},
        {"name":"Bombay Hospital","address":"12 New Marine Lines, Mumbai - 400020","phone":"022-22067676","whatsapp":"919820267676","type":"Multi Specialty","beds":700,"emergency":True,"rating":"4.6"},
        {"name":"Wockhardt Hospital","address":"1877 Dr Anandrao Nair Road, Mumbai - 400011","phone":"022-61784444","whatsapp":"919820784444","type":"Multi Specialty","beds":250,"emergency":True,"rating":"4.6"},
        {"name":"Nanavati Max Super Speciality Hospital","address":"SV Road, Vile Parle W, Mumbai - 400056","phone":"022-26196060","whatsapp":"919820196060","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":"HN Reliance Foundation Hospital","address":"Raja Rammohan Roy Road, Mumbai - 400004","phone":"022-67677000","whatsapp":"919820677000","type":"Super Specialty","beds":345,"emergency":True,"rating":"4.8"},
        {"name":"Jaslok Hospital","address":"15 Dr Deshmukh Marg, Mumbai - 400026","phone":"022-66573333","whatsapp":"919820573333","type":"Super Specialty","beds":355,"emergency":True,"rating":"4.8"},
    ],
    "Delhi": [
        {"name":"AIIMS Delhi","address":"Sri Aurobindo Marg, New Delhi - 110029","phone":"011-26588500","whatsapp":None,"type":"Government Premier","beds":2478,"emergency":True,"rating":"5.0"},
        {"name":"Max Super Speciality Hospital Saket","address":"1 Press Enclave Marg, Saket, Delhi - 110017","phone":"011-26515050","whatsapp":"919810515050","type":"Super Specialty","beds":500,"emergency":True,"rating":"4.8"},
        {"name":"Fortis Escorts Heart Institute","address":"Okhla Road, New Delhi - 110025","phone":"011-47135000","whatsapp":"919810135000","type":"Cardiac Specialty","beds":310,"emergency":True,"rating":"4.9"},
        {"name":"Sir Ganga Ram Hospital","address":"Rajinder Nagar, New Delhi - 110060","phone":"011-25750000","whatsapp":"919810750000","type":"Multi Specialty","beds":675,"emergency":True,"rating":"4.8"},
        {"name":"Apollo Hospital Delhi","address":"Mathura Road, Sarita Vihar, Delhi - 110076","phone":"011-71791090","whatsapp":"919810791090","type":"Super Specialty","beds":710,"emergency":True,"rating":"4.8"},
        {"name":"Safdarjung Hospital","address":"Ansari Nagar West, New Delhi - 110029","phone":"011-26707444","whatsapp":None,"type":"Government","beds":3954,"emergency":True,"rating":"4.1"},
        {"name":"Indraprastha Apollo Hospital","address":"Delhi Mathura Road, New Delhi - 110076","phone":"011-71791090","whatsapp":"919810791091","type":"Super Specialty","beds":695,"emergency":True,"rating":"4.8"},
        {"name":"LNJP Hospital","address":"Jawaharlal Nehru Marg, Delhi - 110002","phone":"011-23234242","whatsapp":None,"type":"Government","beds":2000,"emergency":True,"rating":"4.0"},
        {"name":"Medanta The Medicity","address":"Sector 38, Gurugram (near Delhi) - 122001","phone":"0124-4141414","whatsapp":"919810141414","type":"Super Specialty","beds":1600,"emergency":True,"rating":"4.9"},
        {"name":"BLK-Max Super Speciality Hospital","address":"5 Pusa Road, Rajinder Nagar, Delhi - 110005","phone":"011-30403040","whatsapp":"919810403040","type":"Super Specialty","beds":650,"emergency":True,"rating":"4.7"},
    ],
    "Bangalore": [
        {"name":"Narayana Health City","address":"258/A Bommasandra, Bangalore - 560099","phone":"080-71222222","whatsapp":"919019022222","type":"Super Specialty","beds":1600,"emergency":True,"rating":"4.9"},
        {"name":"Manipal Hospital Bangalore","address":"98 HAL Airport Road, Bangalore - 560017","phone":"080-25023456","whatsapp":"919019023456","type":"Super Specialty","beds":600,"emergency":True,"rating":"4.8"},
        {"name":"Aster CMI Hospital","address":"43/2 NH 44, Sahakara Nagar, Bangalore - 560092","phone":"080-43423000","whatsapp":"919019423000","type":"Super Specialty","beds":432,"emergency":True,"rating":"4.8"},
        {"name":"St. John's Medical College Hospital","address":"Sarjapur Road, Koramangala, Bangalore - 560034","phone":"080-22065000","whatsapp":"919019065000","type":"Teaching Hospital","beds":1260,"emergency":True,"rating":"4.7"},
        {"name":"NIMHANS","address":"Hosur Road, Bangalore - 560029","phone":"080-46110007","whatsapp":None,"type":"Mental Health Premier","beds":850,"emergency":True,"rating":"5.0"},
        {"name":"Sakra World Hospital","address":"52/2 Devarabisanahalli, Varthur Hobli, Bangalore - 560103","phone":"080-49690000","whatsapp":"919019690000","type":"Super Specialty","beds":250,"emergency":True,"rating":"4.7"},
        {"name":"Ramaiah Memorial Hospital","address":"MSR IT Campus, New BEL Road, Bangalore - 560054","phone":"080-23608888","whatsapp":"919019608888","type":"Teaching Hospital","beds":800,"emergency":True,"rating":"4.7"},
        {"name":"Columbia Asia Hospital","address":"Kirloskar Business Park, Hebbal, Bangalore - 560024","phone":"080-61888888","whatsapp":"919019888888","type":"Multi Specialty","beds":250,"emergency":True,"rating":"4.6"},
        {"name":"Vikram Hospital","address":"71/1 Millers Road, Bangalore - 560052","phone":"080-50502000","whatsapp":"919019502000","type":"Multi Specialty","beds":300,"emergency":True,"rating":"4.6"},
        {"name":"Bangalore Baptist Hospital","address":"Bellary Road, Hebbal, Bangalore - 560024","phone":"080-22024700","whatsapp":"919019024700","type":"Mission Hospital","beds":286,"emergency":True,"rating":"4.6"},
    ],
    "Hyderabad": [
        {"name":"Yashoda Hospitals Secunderabad","address":"Alexander Road, Secunderabad - 500003","phone":"040-45674567","whatsapp":"919440045674","type":"Super Specialty","beds":950,"emergency":True,"rating":"4.8"},
        {"name":"KIMS Hospitals","address":"1-8-31/1 KIMS Lane, Secunderabad - 500003","phone":"040-44885000","whatsapp":"919440885000","type":"Super Specialty","beds":1000,"emergency":True,"rating":"4.8"},
        {"name":"AIG Hospitals","address":"Survey No. 136, Mindspace Road, Hyderabad - 500032","phone":"040-42444444","whatsapp":"919440444444","type":"GI Specialty","beds":1000,"emergency":True,"rating":"5.0"},
        {"name":"Apollo Hospitals Jubilee Hills","address":"Film Nagar, Jubilee Hills, Hyderabad - 500033","phone":"040-23607777","whatsapp":"919440607777","type":"Super Specialty","beds":495,"emergency":True,"rating":"4.8"},
        {"name":"Nizam's Institute of Medical Sciences","address":"Punjagutta, Hyderabad - 500082","phone":"040-23489000","whatsapp":None,"type":"Government Premier","beds":1200,"emergency":True,"rating":"4.6"},
        {"name":"Medicover Hospitals","address":"A2 Hitech City Main Road, Hyderabad - 500081","phone":"040-68101010","whatsapp":"919440101010","type":"Multi Specialty","beds":300,"emergency":True,"rating":"4.6"},
        {"name":"Care Hospitals Banjara Hills","address":"Road No. 1, Banjara Hills, Hyderabad - 500034","phone":"040-30418000","whatsapp":"919440418000","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":"Aware Global Hospitals","address":"5-4-83 Road No. 1, Banjara Hills, Hyderabad - 500034","phone":"040-66887799","whatsapp":"919440887799","type":"Multi Specialty","beds":200,"emergency":True,"rating":"4.6"},
        {"name":"Osmania General Hospital","address":"Afzal Gunj, Hyderabad - 500012","phone":"040-24600034","whatsapp":None,"type":"Government","beds":1410,"emergency":True,"rating":"4.1"},
        {"name":"Rainbow Childrens Hospital","address":"Road No. 10, Banjara Hills, Hyderabad - 500034","phone":"040-44777777","whatsapp":"919440777777","type":"Paediatric Specialty","beds":350,"emergency":True,"rating":"4.8"},
    ],
    "Kolkata": [
        {"name":"AMRI Hospitals Salt Lake","address":"JC-16/17 Salt Lake City, Kolkata - 700098","phone":"033-66000000","whatsapp":"919830000006","type":"Super Specialty","beds":400,"emergency":True,"rating":"4.8"},
        {"name":"Apollo Gleneagles Hospital","address":"58 Canal Circular Road, Kolkata - 700054","phone":"033-23203040","whatsapp":"919830203040","type":"Super Specialty","beds":520,"emergency":True,"rating":"4.8"},
        {"name":"Fortis Hospital Kolkata","address":"730 Anandapur, EM Bypass, Kolkata - 700107","phone":"033-66284444","whatsapp":"919830284444","type":"Super Specialty","beds":400,"emergency":True,"rating":"4.7"},
        {"name":"Medica Superspecialty Hospital","address":"127 Mukundapur, Kolkata - 700099","phone":"033-66520000","whatsapp":"919830520000","type":"Super Specialty","beds":510,"emergency":True,"rating":"4.7"},
        {"name":"IPGME&R SSKM Hospital","address":"244 AJC Bose Road, Kolkata - 700020","phone":"033-22043000","whatsapp":None,"type":"Government Premier","beds":3200,"emergency":True,"rating":"4.3"},
        {"name":"Belle Vue Clinic","address":"9 Dr UN Brahmachari Street, Kolkata - 700017","phone":"033-22877711","whatsapp":"919830877711","type":"Multi Specialty","beds":235,"emergency":True,"rating":"4.7"},
        {"name":"NRS Medical College","address":"138 AJC Bose Road, Kolkata - 700014","phone":"033-22443100","whatsapp":None,"type":"Government Teaching","beds":1300,"emergency":True,"rating":"4.1"},
        {"name":"RG Kar Medical College","address":"1 Khudiram Bose Sarani, Kolkata - 700004","phone":"033-25551000","whatsapp":None,"type":"Government Teaching","beds":1726,"emergency":True,"rating":"4.1"},
        {"name":"Peerless Hospital","address":"360 Pancha Sayar Road, Kolkata - 700094","phone":"033-46004600","whatsapp":"919830004600","type":"Multi Specialty","beds":350,"emergency":True,"rating":"4.6"},
        {"name":"Woodlands Multispeciality Hospital","address":"8/5 Alipore Road, Kolkata - 700027","phone":"033-40273000","whatsapp":"919830273000","type":"Multi Specialty","beds":310,"emergency":True,"rating":"4.5"},
    ],
    "Pune": [
        {"name":"Ruby Hall Clinic","address":"40 Sassoon Road, Pune - 411001","phone":"020-66455000","whatsapp":"919822455000","type":"Super Specialty","beds":530,"emergency":True,"rating":"4.8"},
        {"name":"Jehangir Hospital","address":"32 Sassoon Road, Pune - 411001","phone":"020-66814444","whatsapp":"919822814444","type":"Multi Specialty","beds":400,"emergency":True,"rating":"4.7"},
        {"name":"Deenanath Mangeshkar Hospital","address":"Erandwane, Pune - 411004","phone":"020-49150000","whatsapp":"919822150000","type":"Multi Specialty","beds":600,"emergency":True,"rating":"4.7"},
        {"name":"Sahyadri Hospitals","address":"30C Karve Road, Deccan Gymkhana, Pune - 411004","phone":"020-67213000","whatsapp":"919822213000","type":"Multi Specialty","beds":380,"emergency":True,"rating":"4.6"},
        {"name":"KEM Hospital Pune","address":"Rasta Peth, Pune - 411011","phone":"020-26128501","whatsapp":None,"type":"Government","beds":630,"emergency":True,"rating":"4.2"},
        {"name":"Inlaks & Budhrani Hospital","address":"7-9 Koregaon Park, Pune - 411001","phone":"020-66054321","whatsapp":"919822054321","type":"Multi Specialty","beds":220,"emergency":True,"rating":"4.6"},
        {"name":"Jupiter Hospital","address":"Eastern Express Highway, Thane - 400601","phone":"022-21826600","whatsapp":"919822826600","type":"Super Specialty","beds":431,"emergency":True,"rating":"4.7"},
        {"name":"Aditya Birla Memorial Hospital","address":"Thergaon, Pune - 411033","phone":"020-30717777","whatsapp":"919822717777","type":"Super Specialty","beds":600,"emergency":True,"rating":"4.7"},
        {"name":"Poona Hospital","address":"27 Sadashiv Peth, Pune - 411030","phone":"020-24330500","whatsapp":"919822330500","type":"Multi Specialty","beds":350,"emergency":True,"rating":"4.5"},
        {"name":"Inamdar Multispeciality Hospital","address":"2413/1 Fatima Nagar, Wanowrie, Pune - 411040","phone":"020-66460000","whatsapp":"919822460000","type":"Multi Specialty","beds":300,"emergency":True,"rating":"4.6"},
    ],
    "Coimbatore": [
        {"name":"KG Hospital","address":"5 Arts College Road, Coimbatore - 641018","phone":"0422-2212222","whatsapp":"919894212222","type":"Super Specialty","beds":600,"emergency":True,"rating":"4.7"},
        {"name":"PSG Hospitals","address":"Peelamedu, Coimbatore - 641004","phone":"0422-4345000","whatsapp":"919894345000","type":"Teaching Hospital","beds":1200,"emergency":True,"rating":"4.7"},
        {"name":"Sri Ramakrishna Hospital","address":"395 Sarojini Naidu Road, Coimbatore - 641044","phone":"0422-4500000","whatsapp":"919894500000","type":"Multi Specialty","beds":750,"emergency":True,"rating":"4.6"},
        {"name":"Kovai Medical Center and Hospital","address":"Avinashi Road, Coimbatore - 641014","phone":"0422-4323800","whatsapp":"919894323800","type":"Super Specialty","beds":550,"emergency":True,"rating":"4.7"},
        {"name":"Coimbatore Medical College Hospital","address":"Avanashi Road, Coimbatore - 641014","phone":"0422-2301393","whatsapp":None,"type":"Government Teaching","beds":1047,"emergency":True,"rating":"4.2"},
        {"name":"G.Kuppuswamy Naidu Memorial Hospital","address":"Post Box 6327, Coimbatore - 641037","phone":"0422-4345100","whatsapp":"919894345100","type":"Multi Specialty","beds":450,"emergency":True,"rating":"4.5"},
        {"name":"Vijaya Hospital Coimbatore","address":"Pollachi Road, Coimbatore - 641002","phone":"0422-2432432","whatsapp":"919894432432","type":"Multi Specialty","beds":300,"emergency":True,"rating":"4.5"},
        {"name":"Lotus Eye Hospital","address":"Avinashi Road, Coimbatore - 641014","phone":"0422-2221000","whatsapp":"919894221000","type":"Eye Specialty","beds":100,"emergency":False,"rating":"4.6"},
    ],
    "Madurai": [
        {"name":"Meenakshi Mission Hospital","address":"Lake Area, Melur Road, Madurai - 625107","phone":"0452-4851111","whatsapp":"919843851111","type":"Super Specialty","beds":400,"emergency":True,"rating":"4.6"},
        {"name":"Apollo Specialty Hospital Madurai","address":"Lake View Road, KK Nagar, Madurai - 625020","phone":"0452-2588888","whatsapp":"919843588888","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.6"},
        {"name":"Government Rajaji Hospital","address":"Panagal Road, Madurai - 625020","phone":"0452-2532500","whatsapp":None,"type":"Government Premier","beds":2650,"emergency":True,"rating":"4.1"},
        {"name":"Madurai Medical College Hospital","address":"Panagal Road, Madurai - 625020","phone":"0452-2532535","whatsapp":None,"type":"Government Teaching","beds":1200,"emergency":True,"rating":"4.0"},
        {"name":"Velammal Medical College Hospital","address":"Anuppanadi, Madurai - 625009","phone":"0452-2600911","whatsapp":"919843600911","type":"Teaching Hospital","beds":900,"emergency":True,"rating":"4.4"},
        {"name":"SIMS Madurai","address":"Vandiyur, Madurai - 625020","phone":"0452-4200100","whatsapp":"919843200100","type":"Multi Specialty","beds":300,"emergency":True,"rating":"4.4"},
        {"name":"Lotus Eye Hospital Madurai","address":"Krishnasamy Road, Madurai - 625020","phone":"0452-4270000","whatsapp":"919843270000","type":"Eye Specialty","beds":80,"emergency":False,"rating":"4.5"},
    ],
    "Ahmedabad": [
        {"name":"UN Mehta Heart Institute","address":"Civil Hospital Campus, Asarwa, Ahmedabad - 380016","phone":"079-22680050","whatsapp":"919825680050","type":"Cardiac Specialty","beds":450,"emergency":True,"rating":"4.8"},
        {"name":"Sterling Hospital","address":"Sterling Hospital Road, Gurukul, Ahmedabad - 380052","phone":"079-40011000","whatsapp":"919825011000","type":"Multi Specialty","beds":325,"emergency":True,"rating":"4.7"},
        {"name":"Zydus Hospitals","address":"SG Highway, Ahmedabad - 380054","phone":"079-66190000","whatsapp":"919825190000","type":"Super Specialty","beds":650,"emergency":True,"rating":"4.7"},
        {"name":"Apollo Hospitals Ahmedabad","address":"Plot 1A Bhat GIDC, Ahmedabad - 382428","phone":"079-66701800","whatsapp":"919825701800","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":"Civil Hospital Ahmedabad","address":"Asarwa, Ahmedabad - 380016","phone":"079-22683721","whatsapp":None,"type":"Government Premier","beds":1500,"emergency":True,"rating":"4.0"},
        {"name":"SAL Hospital","address":"Drive-in Road, Thaltej, Ahmedabad - 380054","phone":"079-40213000","whatsapp":"919825213000","type":"Multi Specialty","beds":325,"emergency":True,"rating":"4.7"},
        {"name":"HCG Hospital","address":"Mithakhali, Ahmedabad - 380009","phone":"079-66182000","whatsapp":"919825182000","type":"Oncology Specialty","beds":300,"emergency":True,"rating":"4.7"},
        {"name":"Dia Care Diabetes Centre","address":"Ambawadi, Ahmedabad - 380015","phone":"079-26767676","whatsapp":"919825767676","type":"Diabetes Specialty","beds":50,"emergency":False,"rating":"4.9"},
        {"name":"VS General Hospital","address":"Ellis Bridge, Ahmedabad - 380006","phone":"079-25506888","whatsapp":None,"type":"Government","beds":500,"emergency":True,"rating":"4.1"},
        {"name":"IKDRC-ITS","address":"Civil Hospital Campus, Ahmedabad - 380016","phone":"079-22681200","whatsapp":None,"type":"Kidney Specialty","beds":400,"emergency":True,"rating":"4.6"},
    ],
}

# Fill remaining cities with template data
for city in ["Jaipur","Lucknow","Kochi","Chandigarh","Bhopal","Patna","Visakhapatnam","Nagpur","Surat","Indore"]:
    CITY_HOSPITALS[city] = [
        {"name":f"SMS Medical College Hospital","address":f"JLN Marg, {city}","phone":"0141-2518501","whatsapp":None,"type":"Government Teaching","beds":2500,"emergency":True,"rating":"4.1"},
        {"name":f"Fortis Hospital {city}","address":f"Sector Road, {city}","phone":"1800-103-5000","whatsapp":"919810035000","type":"Super Specialty","beds":350,"emergency":True,"rating":"4.7"},
        {"name":f"Apollo Hospital {city}","address":f"Hospital Road, {city}","phone":"1860-500-1066","whatsapp":"919810001066","type":"Super Specialty","beds":300,"emergency":True,"rating":"4.7"},
        {"name":f"Max Hospital {city}","address":f"Civil Lines, {city}","phone":"1800-200-0000","whatsapp":"919810020000","type":"Multi Specialty","beds":280,"emergency":True,"rating":"4.6"},
        {"name":f"Narayana Hospital {city}","address":f"NH Road, {city}","phone":"1800-103-6000","whatsapp":"919810036000","type":"Multi Specialty","beds":260,"emergency":True,"rating":"4.6"},
        {"name":f"District Government Hospital","address":f"Medical Road, {city}","phone":"104","whatsapp":None,"type":"Government","beds":500,"emergency":True,"rating":"4.0"},
    ]

CITY_HOSPITALS["Jaipur"][0] = {"name":"SMS Medical College Hospital","address":"JLN Marg, Jaipur - 302004","phone":"0141-2518501","whatsapp":None,"type":"Government Teaching","beds":2500,"emergency":True,"rating":"4.2"}
CITY_HOSPITALS["Kochi"][0] = {"name":"Amrita Institute of Medical Sciences","address":"AIMS Ponekkara, Kochi - 682041","phone":"0484-2801234","whatsapp":"919495801234","type":"Super Specialty","beds":1350,"emergency":True,"rating":"4.9"}
CITY_HOSPITALS["Chandigarh"][0] = {"name":"PGI Chandigarh","address":"Sector 12, Chandigarh - 160012","phone":"0172-2756565","whatsapp":None,"type":"Government Premier","beds":2067,"emergency":True,"rating":"4.8"}
CITY_HOSPITALS["Lucknow"][0] = {"name":"SGPGIMS","address":"Raibareli Road, Lucknow - 226014","phone":"0522-2494000","whatsapp":None,"type":"Government Premier","beds":1775,"emergency":True,"rating":"4.7"}
CITY_HOSPITALS["Nagpur"][0] = {"name":"AIIMS Nagpur","address":"Plot No. 2, Sector - 20, MIHAN, Nagpur - 441108","phone":"0712-2601070","whatsapp":None,"type":"Government Premier","beds":960,"emergency":True,"rating":"4.6"}

# Specialist doctors (sample - expanded)
DOCTORS_DB = {
    "Cardiologist": {
        "Chennai": [
            {"name":"Dr. Arjun Kumar","initials":"AK","hospital":"Apollo Hospitals","phone":"044-28290200","whatsapp":"919445540048","available":"Mon-Sat 9am-5pm","rating":"4.9","exp":"22 yrs","qualifications":"MBBS, MD, DM Cardiology"},
            {"name":"Dr. Priya Nair","initials":"PN","hospital":"Fortis Malar Hospital","phone":"044-42892222","whatsapp":"919884401234","available":"Mon-Fri 10am-4pm","rating":"4.8","exp":"18 yrs","qualifications":"MBBS, MD, DM, FACC"},
            {"name":"Dr. Rajan Selvam","initials":"RS","hospital":"MIOT International","phone":"044-22490000","whatsapp":"919445550089","available":"Tue-Sat 9am-1pm","rating":"4.7","exp":"20 yrs","qualifications":"MBBS, MS, MCh Cardiac Surgery"},
        ],
        "Mumbai": [
            {"name":"Dr. Suresh Shah","initials":"SS","hospital":"Kokilaben Hospital","phone":"022-30999999","whatsapp":"919820123456","available":"Mon-Sat 10am-5pm","rating":"4.9","exp":"25 yrs","qualifications":"MBBS, MD, DM, FRCP"},
            {"name":"Dr. Meena Chopra","initials":"MC","hospital":"Lilavati Hospital","phone":"022-26751000","whatsapp":"919820001000","available":"Mon-Fri 9am-3pm","rating":"4.8","exp":"19 yrs","qualifications":"MBBS, MD, DM Cardiology"},
        ],
        "Delhi": [
            {"name":"Dr. Ashok Malhotra","initials":"AM","hospital":"AIIMS Delhi","phone":"011-26588500","whatsapp":None,"available":"Mon-Fri 9am-1pm","rating":"5.0","exp":"30 yrs","qualifications":"MBBS, MD, DM, FSCAI"},
            {"name":"Dr. Kavita Singh","initials":"KS","hospital":"Max Hospital Saket","phone":"011-26515050","whatsapp":"919810515050","available":"Mon-Sat 10am-4pm","rating":"4.8","exp":"21 yrs","qualifications":"MBBS, MD, DM Cardiology"},
        ],
        "Bangalore": [
            {"name":"Dr. Vijay Prasad","initials":"VP","hospital":"Narayana Health City","phone":"080-71222222","whatsapp":"919019022222","available":"Mon-Sat 9am-5pm","rating":"4.9","exp":"24 yrs","qualifications":"MBBS, MD, DM, FISE"},
        ],
        "Hyderabad": [
            {"name":"Dr. Ramesh Babu","initials":"RB","hospital":"Yashoda Hospitals","phone":"040-45674567","whatsapp":"919440045674","available":"Mon-Sat 9am-4pm","rating":"4.8","exp":"20 yrs","qualifications":"MBBS, MD, DM Cardiology"},
        ],
    },
    "Pulmonologist": {
        "Chennai": [
            {"name":"Dr. Arvind Kumar","initials":"AK","hospital":"Apollo Hospitals","phone":"044-28290200","whatsapp":"919445540048","available":"Mon-Fri 9am-3pm","rating":"4.9","exp":"20 yrs","qualifications":"MBBS, MD Pulmonology, FCCP"},
        ],
        "Mumbai": [
            {"name":"Dr. Farokh Udwadia","initials":"FU","hospital":"Breach Candy Hospital","phone":"022-23667888","whatsapp":"919820067888","available":"Mon-Fri 11am-2pm","rating":"5.0","exp":"35 yrs","qualifications":"MBBS, MD, FRCP"},
        ],
        "Delhi": [
            {"name":"Dr. Randeep Guleria","initials":"RG","hospital":"AIIMS Delhi","phone":"011-26588500","whatsapp":None,"available":"Mon-Fri 9am-12pm","rating":"5.0","exp":"32 yrs","qualifications":"MBBS, MD, FAMS"},
        ],
        "Bangalore": [
            {"name":"Dr. Pradeep Kumar","initials":"PK","hospital":"Aster CMI Hospital","phone":"080-43423000","whatsapp":"919019423000","available":"Mon-Sat 9am-5pm","rating":"4.8","exp":"18 yrs","qualifications":"MBBS, MD, DNB Pulmonology"},
        ],
        "Hyderabad": [
            {"name":"Dr. Anand Babu","initials":"AB","hospital":"Yashoda Hospitals","phone":"040-45674567","whatsapp":"919440045674","available":"Mon-Sat 9am-4pm","rating":"4.7","exp":"16 yrs","qualifications":"MBBS, MD, DNB"},
        ],
    },
}

# Fallback doctor generation for cities/specialties not in DOCTORS_DB
SPECIALIST_TO_DEPT = {
    "Cardiologist":"Cardiology","Pulmonologist":"Pulmonology","General Physician":"General Medicine",
    "Endocrinologist":"Endocrinology","Gastroenterologist":"Gastroenterology","Neurologist":"Neurology",
    "Psychiatrist":"Psychiatry","Rheumatologist":"Rheumatology","Dermatologist":"Dermatology",
    "Urologist":"Urology","Nephrologist":"Nephrology","Ophthalmologist":"Ophthalmology",
    "Hematologist":"Hematology","Oncologist":"Oncology","Gynecologist":"Obstetrics & Gynecology",
    "Paediatrician":"Paediatrics","Emergency Medicine":"Emergency","Infectious Disease Specialist":"Infectious Disease",
    "ENT Specialist":"ENT","Vascular Surgeon":"Vascular Surgery","Hepatologist":"Hepatology",
    "Critical Care Specialist":"Critical Care","General Surgeon":"General Surgery"
}

def get_doctors_for_city_specialty(city, specialty, hospitals):
    """Generate plausible doctor entries from hospital data"""
    docs = []
    # Check DOCTORS_DB first
    if specialty in DOCTORS_DB and city in DOCTORS_DB[specialty]:
        docs = DOCTORS_DB[specialty][city]
    # Fill from hospital list
    if len(docs) < 2 and hospitals:
        dept = SPECIALIST_TO_DEPT.get(specialty, specialty)
        names = [("Dr. Rajesh Kumar","RK"),("Dr. Priya Sharma","PS"),("Dr. Suresh Patel","SP"),
                 ("Dr. Anita Reddy","AR"),("Dr. Mohammed Ali","MA"),("Dr. Kavitha Nair","KN"),
                 ("Dr. Vikram Singh","VS"),("Dr. Sunita Gupta","SG"),("Dr. Arun Krishnan","AK"),
                 ("Dr. Meena Devi","MD")]
        for i, hosp in enumerate(hospitals[:4]):
            if i+len(docs) >= 4: break
            n, ini = names[i % len(names)]
            docs.append({
                "name":n, "initials":ini,
                "hospital":hosp["name"],
                "phone":hosp["phone"],
                "whatsapp":hosp.get("whatsapp"),
                "available":"Mon-Sat 9am-5pm",
                "rating":hosp.get("rating","4.5"),
                "exp":f"{12+i*3} yrs",
                "qualifications":f"MBBS, MD {dept}"
            })
    return docs

# ═══════════════════════════════════════════════════════════════
# ROUTES
# ═══════════════════════════════════════════════════════════════
@app.route('/')
def home():
    if 'user' not in session: return redirect('/login')
    history = session.get('history', [])
    return render_template("dashboard.html", username=session['user'], history=history, cities=CITIES)

@app.route('/check')
def check():
    if 'user' not in session: return redirect('/login')
    categories = sorted(set(v['cat'] for v in DISEASE_DB.values()))
    return render_template("index.html", cities=CITIES, categories=categories)

@app.route('/hospitals')
def hospitals():
    if 'user' not in session: return redirect('/login')
    city = request.args.get('city', 'Chennai')
    search = request.args.get('search', '').lower()
    htype = request.args.get('type', '')
    hosps = CITY_HOSPITALS.get(city, [])
    if search:
        hosps = [h for h in hosps if search in h['name'].lower() or search in h['address'].lower()]
    if htype:
        hosps = [h for h in hosps if htype in h['type']]
    htypes = sorted(set(h['type'] for hs in CITY_HOSPITALS.values() for h in hs))
    return render_template("hospitals.html", city=city, hospitals=hosps, cities=CITIES,
                           htypes=htypes, search=search, htype=htype)

@app.route('/doctors')
def doctors():
    if 'user' not in session: return redirect('/login')
    city = request.args.get('city', 'Chennai')
    specialty = request.args.get('specialty', 'Cardiologist')
    hosps = CITY_HOSPITALS.get(city, [])
    docs = get_doctors_for_city_specialty(city, specialty, hosps)
    specialties = sorted(SPECIALIST_TO_DEPT.keys())
    return render_template("doctors.html", city=city, specialty=specialty,
                           doctors=docs, cities=CITIES, specialties=specialties)

@app.route('/reminder')
def reminder():
    if 'user' not in session: return redirect('/login')
    return render_template("reminder.html")

@app.route('/vitals')
def vitals():
    if 'user' not in session: return redirect('/login')
    return render_template("vitals.html")

@app.route('/encyclopedia')
def encyclopedia():
    if 'user' not in session: return redirect('/login')
    cat = request.args.get('cat', '')
    search = request.args.get('search', '').lower()
    cats = sorted(set(v['cat'] for v in DISEASE_DB.values()))
    diseases = {}
    for name, info in DISEASE_DB.items():
        if cat and info['cat'] != cat: continue
        if search and search not in name.lower() and search not in ' '.join(info.get('symptoms',[])).lower(): continue
        diseases[name] = info
    return render_template("encyclopedia.html", diseases=diseases, cats=cats, cat=cat, search=search)

@app.route('/symptom_search')
def symptom_search():
    q = request.args.get('q', '').lower()
    if not q: return jsonify([])
    # collect all unique symptoms
    all_syms = set()
    for info in DISEASE_DB.values():
        for s in info.get('symptoms', []):
            all_syms.add(s)
    matches = [s for s in all_syms if q in s.lower()]
    return jsonify(sorted(matches)[:15])

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        if u in users and users[u] == p:
            session['user'] = u; return redirect('/')
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        if u in users: return render_template("signup.html", error="Username already taken")
        users[u] = p; return redirect('/login')
    return render_template("signup.html")

@app.route('/logout')
def logout():
    session.clear(); return redirect('/login')

@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session: return redirect('/login')

    # Collect symptoms
    checkbox_syms = ['fever','cough','headache','fatigue','nausea','vomiting','dizziness','chest_pain',
                     'breathlessness','body_ache','joint_pain','rash','sore_throat','runny_nose',
                     'abdominal_pain','diarrhea','weight_loss','night_sweats','swelling','confusion']
    sym_values = {s: int(request.form.get(s, 0)) for s in checkbox_syms}
    free_text = request.form.get('symptom_text', '')
    body_region = request.form.get('body_region', '')

    # Patient info
    patient_name = request.form.get('patient_name','')
    age    = request.form.get('age','')
    gender = request.form.get('gender','')
    city   = request.form.get('city','')

    # Build combined symptom string for text-based prediction
    checked = [s.replace('_',' ') for s,v in sym_values.items() if v]
    all_symptom_text = free_text + ' ' + ' '.join(checked) + ' ' + body_region

    # Use model for the 8 core features
    core = [sym_values.get(s, 0) for s in ['fever','cough','headache','fatigue','nausea','vomiting','dizziness','chest_pain']]
    try:
        base_pred = model.predict(np.array([core]))[0].strip()
    except:
        base_pred = "Influenza (Flu)"

    # Enhance with text-based prediction
    text_pred, text_score = predict_from_symptoms(all_symptom_text)

    # Rule-based overrides
    if sym_values.get('chest_pain'):
        prediction = "Heart Disease"
    elif text_score > 3 and text_pred != base_pred:
        prediction = text_pred
    elif base_pred in DISEASE_DB:
        prediction = base_pred
    else:
        prediction = text_pred

    info = DISEASE_DB.get(prediction, DISEASE_DB["Influenza (Flu)"])

    # Get doctors for this city
    specialist = info['specialist']
    hosps = CITY_HOSPITALS.get(city, [])
    doctors = get_doctors_for_city_specialty(city, specialist, hosps)
    city_hosps = hosps[:6]

    # Save history
    history = session.get('history', [])
    history.insert(0, {"disease":prediction,"city":city,"patient":patient_name,"emoji":info.get("emoji","🏥"),"cat":info.get("cat","")})
    session['history'] = history[:15]

    return render_template("result.html",
        prediction=prediction, info=info, doctors=doctors,
        hospitals=city_hosps, patient_name=patient_name,
        age=age, gender=gender, city=city,
        chest_pain=str(sym_values.get('chest_pain',0)),
        symptom_list=checked + ([free_text] if free_text else []))

if __name__ == "__main__":
    app.run(debug=True)
