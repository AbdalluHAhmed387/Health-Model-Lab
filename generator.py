import numpy as np
import pandas as pd

def generate(seed=42,n=30000,shifted=False):
    np.random.seed(seed)



    # ===== Ø§Ù„ØªÙˆØ²ÙŠØ¹ (Imbalance + Healthy Ù…ÙˆØ¬ÙˆØ¯) =====
    conditions = np.random.choice(
        ["Hypertension","Diabetes","Obesity","Asthma","Arthritis","Cancer","Healthy"],
        size=n,
        p=[0.28,0.25,0.15,0.08,0.07,0.05,0.12]
    )

    genders = np.random.choice(["Male","Female"], size=n)
    ages, glucose, bp, bmi, oxygen, length_stay = [], [], [], [], [], []
    cholesterol, triglycerides, hba1c = [], [], []
    smoking, alcohol, activity, diet, fam_hist, stress, sleep = [], [], [], [], [], [], []

    for c in conditions:
        # Ù‚ÙŠÙ… Ø£Ø³Ø§Ø³ÙŠØ©
        if c=="Diabetes":
            age = np.random.randint(40,75)
            g = np.random.normal(180,40)
            b = np.random.normal(140,15)
            m = np.random.normal(29,5)
            o2 = np.random.normal(95,3)
            stay = np.random.randint(3,9)
            chol = np.random.normal(210,30)
            trig = np.random.normal(180,40)
            hba = np.random.normal(8,1.2)
            smk = np.random.choice([0,1], p=[0.8,0.2])
            alc = np.random.choice([0,1], p=[0.8,0.2])
            act = np.random.normal(3,1.5)
            diet_q = np.random.normal(3,1.2)
            fam = 1 if np.random.rand()<0.6 else 0
            strss = np.random.normal(6,2)
            slp = np.random.normal(6,1)
        elif c=="Hypertension":
            age = np.random.randint(45,85)
            g = np.random.normal(110,20)
            b = np.random.normal(160,20)
            m = np.random.normal(28,4)
            o2 = np.random.normal(95,3)
            stay = np.random.randint(2,7)
            chol = np.random.normal(230,35)
            trig = np.random.normal(190,50)
            hba = np.random.normal(5.8,0.7)
            smk = np.random.choice([0,1], p=[0.6,0.4])
            alc = np.random.choice([0,1], p=[0.7,0.3])
            act = np.random.normal(4,1.5)
            diet_q = np.random.normal(4,1.5)
            fam = 1 if np.random.rand()<0.5 else 0
            strss = np.random.normal(7,2)
            slp = np.random.normal(6,1.2)
        elif c=="Obesity":
            age = np.random.randint(25,65)
            g = np.random.normal(105,15)
            b = np.random.normal(135,15)
            m = np.random.normal(35,6)
            o2 = np.random.normal(96,3)
            stay = np.random.randint(2,6)
            chol = np.random.normal(220,30)
            trig = np.random.normal(200,60)
            hba = np.random.normal(6,0.8)
            smk = np.random.choice([0,1], p=[0.75,0.25])
            alc = np.random.choice([0,1], p=[0.7,0.3])
            act = np.random.normal(2,1)
            diet_q = np.random.normal(3,1)
            fam = 1 if np.random.rand()<0.4 else 0
            strss = np.random.normal(5,2)
            slp = np.random.normal(6.5,1)
        elif c=="Asthma":
            age = np.random.randint(10,60)
            g = np.random.normal(100,10)
            b = np.random.normal(125,15)
            m = np.random.normal(25,4)
            o2 = np.random.normal(90,6)
            stay = np.random.randint(2,7)
            chol = np.random.normal(200,25)
            trig = np.random.normal(160,30)
            hba = np.random.normal(5.5,0.6)
            smk = np.random.choice([0,1], p=[0.7,0.3])
            alc = np.random.choice([0,1], p=[0.85,0.15])
            act = np.random.normal(5,1.5)
            diet_q = np.random.normal(5,1.5)
            fam = 1 if np.random.rand()<0.3 else 0
            strss = np.random.normal(6,2)
            slp = np.random.normal(5.5,1)
        elif c=="Cancer":
            age = np.random.randint(30,80)
            g = np.random.normal(110,20)
            b = np.random.normal(130,15)
            m = np.random.normal(26,4)
            o2 = np.random.normal(93,5)
            stay = np.random.randint(7,20)
            chol = np.random.normal(215,25)
            trig = np.random.normal(170,40)
            hba = np.random.normal(5.9,0.8)
            smk = np.random.choice([0,1], p=[0.5,0.5])
            alc = np.random.choice([0,1], p=[0.7,0.3])
            act = np.random.normal(4,1.5)
            diet_q = np.random.normal(4,1.5)
            fam = 1 if np.random.rand()<0.3 else 0
            strss = np.random.normal(8,2)
            slp = np.random.normal(5.5,1)
        elif c=="Arthritis":
            age = np.random.randint(50,90)
            g = np.random.normal(100,15)
            b = np.random.normal(135,15)
            m = np.random.normal(27,5)
            o2 = np.random.normal(96,3)
            stay = np.random.randint(2,6)
            chol = np.random.normal(210,25)
            trig = np.random.normal(170,35)
            hba = np.random.normal(5.7,0.6)
            smk = np.random.choice([0,1], p=[0.8,0.2])
            alc = np.random.choice([0,1], p=[0.8,0.2])
            act = np.random.normal(3,1.2)
            diet_q = np.random.normal(4,1)
            fam = 1 if np.random.rand()<0.4 else 0
            strss = np.random.normal(5,2)
            slp = np.random.normal(6.5,1)
        else: # Healthy
            age = np.random.randint(18,70)
            g = np.random.normal(95,15)
            b = np.random.normal(120,10)
            m = np.random.normal(24,4)
            o2 = np.random.normal(97,2)
            stay = np.random.randint(1,3)
            chol = np.random.normal(180,20)
            trig = np.random.normal(130,20)
            hba = np.random.normal(5.2,0.3)
            smk = np.random.choice([0,1], p=[0.9,0.1])
            alc = np.random.choice([0,1], p=[0.85,0.15])
            act = np.random.normal(7,1.5)
            diet_q = np.random.normal(7,1.5)
            fam = 1 if np.random.rand()<0.2 else 0
            strss = np.random.normal(4,1.5)
            slp = np.random.normal(7.5,0.8)

        ages.append(age); glucose.append(g); bp.append(b); bmi.append(m)
        oxygen.append(o2); length_stay.append(stay)
        cholesterol.append(chol); triglycerides.append(trig); hba1c.append(hba)
        smoking.append(smk); alcohol.append(alc); activity.append(act); diet.append(diet_q)
        fam_hist.append(fam); stress.append(strss); sleep.append(slp)

    # ===== Ø¨Ù†Ø§Ø¡ Ø§Ù„Ø¯Ø§ØªØ§ =====
    df = pd.DataFrame({
        "Age":np.round(ages,2),
        "Gender":genders,
        "Medical Condition":conditions,
        "Glucose":np.round(glucose,2),
        "Blood Pressure":np.round(bp,2),
        "BMI":np.round(bmi,2),
        "Oxygen Saturation":np.round(oxygen,2),
        "LengthOfStay":length_stay,
        "Cholesterol":np.round(cholesterol,2),
        "Triglycerides":np.round(triglycerides,2),
        "HbA1c":np.round(hba1c,2),
        "Smoking":smoking,
        "Alcohol":alcohol,
        "Physical Activity":np.round(activity,2),
        "Diet Score":np.round(diet,2),
        "Family History":fam_hist,
        "Stress Level":np.round(stress,2),
        "Sleep Hours":np.round(sleep,2)
    })


    if shifted:
        # Stress test with closer group centers and noisier observations.
        rng=np.random.default_rng(seed+1)
        for k in ['Glucose','Blood Pressure','BMI','Oxygen Saturation','Cholesterol','Triglycerides','HbA1c','Physical Activity','Diet Score','Stress Level','Sleep Hours']:
            df[k]=(df[k]*.75+.25*df[k].mean()+rng.normal(0,.20*df[k].std(),n)).round(2)
    for col in df.columns[:5]:
        df.loc[df.sample(frac=.15).index,col]=np.nan
    df['random_notes']=np.random.choice(['###','??','lorem','ipsum'],size=n)
    df['noise_col']=np.random.randn(n)*100
    return df

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('output')
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--shifted',action='store_true')
    args=parser.parse_args()
    generate(seed=args.seed,shifted=args.shifted).to_csv(args.output,index=False,mode='x')
