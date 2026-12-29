# RAG Part 3 Evaluation — `separate_queries` (top_k=5 per paper)

## Summary Comparison Table

| Pair | Gold Type | Assgn 1 (`prompt_2`) | Assgn 2 Baseline | Assgn 2 Separate Queries | Improved Match? |
|---|---|---|---|---|---|
| `pair_01` | `methodological_disagreement` | `methodological_disagreement` | `definition_scope_mismatch` | `definition_scope_mismatch` | NO |
| `pair_02` | `definition_scope_mismatch` | `methodological_disagreement` | `methodological_disagreement` | `definition_scope_mismatch` | YES |
| `pair_03` | `methodological_disagreement` | `methodological_disagreement` | `methodological_disagreement` | `methodological_disagreement` | YES |

---

## pair_01

- **Query A:** empirical results, outcome definitions, and tables regarding employment effects of guaranteed income for low-income U.S. adults in the two-state experimental evidence
- **Query B:** quantitative results and tables on employment outcomes for the $500 per month guaranteed income treatment group in the Stockton randomized controlled trial
- **Gold Type:** `methodological_disagreement`
- **Improved RAG Type:** `definition_scope_mismatch`
- **RAG Claim:** The effect of a guaranteed income on employment outcomes.

### Improved RAG Explanation (with citations)

Paper A focuses on the impact of guaranteed income on employment, including job search actions and barriers to employment [Paper A, Table A.16, p. 79-80] and employment levels [Paper A, Table IV, p. 41]. In contrast, Paper B investigates primary outcomes of income volatility, physical and mental health, agency, and financial wellbeing [Paper B, Abstract, p. 1]. Because the provided passages for Paper B do not report findings on employment, the apparent conflict is a result of different research scopes and primary outcome definitions.

### Gold Evidence Checklist

- **Gold `evidence_a`:** Abstract; Section V.A and footnote 19; Table III (rows 5–8, 11); Table IV (rows 1, 4); Appendix Figure B.9
- **Gold `evidence_b`:** Methods (employment coding paragraph); Results ('Secondary outcomes' paragraph); Table 8; Discussion (paragraph 2)

### Retrieved Passages — Paper A

**1. [Paper A, Title / Header, p. 2]** (`pair_01_A_0006`, sim=0.8842)

> The Employment Effects of a Guaranteed Income: Experimental Evidence from Two U.S. States   Eva Vivalt, Elizabeth Rhodes, Alexander W. Bartik, David E. Broockman, Patrick Krause, and Sarah Miller   NBER Working Paper No. 32719 July 2024, Revised August 2026 JEL No. H0, J01, J08

**2. [Paper A, Table A.8: Impact of Guaranteed Income on Income and Employment: Lee Bounds using UI Data, p. 71]** (`pair_01_A_0245`, sim=0.861)

> **Table A.9:** Impact of Guaranteed Income on Employment: Second/Third/Fourth Jobs

**3. [Paper A, Table IV: Impact of Guaranteed Income on Employment, p. 41]** (`pair_01_A_0191`, sim=0.8591)

> Table IV: Impact of Guaranteed Income on Employment

**4. [Paper A, Table A.16: Impact of Guaranteed Income on Barriers to Employment, p. 80]** (`pair_01_A_0274`, sim=0.8582)

> **Table A.18:** Impact of Guaranteed Income on Employment Preferences and Job Search: Actions Taken to Search for Work

**5. [Paper A, Table A.16: Impact of Guaranteed Income on Barriers to Employment, p. 79]** (`pair_01_A_0270`, sim=0.8529)

> **Table A.17:** Impact of Guaranteed Income on Employment Preferences and Job Search

### Retrieved Passages — Paper B

**1. [Paper B, Abstract, p. 1]** (`pair_01_B_0004`, sim=0.856)

> Abstract: The purpose of this experiment was to test the effects of a $500 per month guaranteed income for 2 years on health and financial outcomes. A mixedmethods randomized controlled trial in Stockton, CA, USA enrolled 131 individuals to the treatment condition and 200 to control to receive a guaranteed income from February 2019 to January 2021. Quantitative data collection began 3 months prior to allocation at 6-month intervals concluding 6 months after withdrawal of the intervention. Qualitative data collection included 105 interviews across 3 stages. The primary outcomes were income volatility, physical and mental health, agency, and financial wellbeing. The treatment condition reported lower rates of income volatility than control, lower mental distress, better energy and physical functioning, greater agency to explore new

**2. [Paper B, Quantitative Measurement and Analysis, p. 3]** (`pair_01_B_0015`, sim=0.7906)

> **Primary outcomes** Income volatility was measured monthly through self-reporting via SMS. Only values listed as $0 per month in the treatment group were imputed at $500 to reflect the receipt of the guaranteed income. Income volatility was calculated by the coefficient of variation, and can be understood as the month over month swing in income. For example, if a person earns $2000 per month, and their coefficient of variation in income over the observation period is 0.25, they experience an average monthly change in income of $500. One-tailed _t_ -tests at each time point (baseline to 1 year and second year) were conducted. Physical functioning and psychological distress were measured, respectively, every 6 months via the Short Form Health Survey-36 [21] (SF-36) and the Kessler 10 [22]. Both are widely used instruments to measure self-reported physical and emotional health in clinical and survey research settings with diverse populations

**3. [Paper B, Impact of Guaranteed Income on Health, Finances, and Agency: Findings from the Stockton Randomized Controlled Trial, p. 1]** (`pair_01_B_0002`, sim=0.7866)

> Impact of Guaranteed Income on Health, Finances, and Agency: Findings from the Stockton Randomized Controlled Trial

**4. [Paper B, Methods, p. 2]** (`pair_01_B_0012`, sim=0.7838)

> Recruitment used a stratified random sample of households within census tracts at or below Stockton’s household area median income of $46,033. Forty-two census tracts meeting criteria were selected, and Delivery Sequence File (DSF) lists were purchased from a licensed vendor. A percentage of addresses was drawn from each tract based on population proportion. A mailer to participate in SEED and research was sent to 4200 households. Mailers were addressed to households allowing anyone to respond thereby assisting in mitigating benefits loss [20]. Mailers included a Qualtrics link for the baseline, with a consent form on the opening page. Consented participants were randomized, using simple random assignment in Stata with allocation concealment. The research team generated the random allocation sequence and assignment. SEED staff enrolled participants into treatment.

**5. [Paper B, Quantitative Measurement and Analysis, p. 3]** (`pair_01_B_0020`, sim=0.7579)

> A key tenant of guaranteed income is unconditionality; thus, even members of the treatment group were not compelled to participate in research activities as a condition of receiving the guaranteed income. Statistical power was limited by attrition and differential outcomes of the politically purposive cohort ( _n_ = 14) [25] which required exclusion. By endline, retention was approximately 35% in control and 55% in treatment dependent upon outcome measure. Per the preanalysis plan [26], attrition was not found to be correlated with group assignment, could not be predicted from baseline characteristics, and baseline characteristics of attritors were not different from those in control. Treatment effects were not bounded. While multiple imputation methods could have bolstered statistical power, it was employed due to the conditions of the pre-analysis plan. Analysis proceeded as intention to treat.


---

## pair_02

- **Query A:** Results and tables for weight loss and fat loss comparing early time-restricted eating (eTRE) versus eating over 12 or more hours in adults with obesity.
- **Query B:** Primary outcome weight loss results and tables comparing 16:8-hour time-restricted eating (TRE) versus consistent meal timing (CMT) in women and men with overweight and obesity.
- **Gold Type:** `definition_scope_mismatch`
- **Improved RAG Type:** `definition_scope_mismatch`
- **RAG Claim:** Whether time-restricted eating (TRE) is more effective for weight loss than a control group eating over a longer window.

### Improved RAG Explanation (with citations)

Paper A found that early time-restricted eating (eTRE), which involves stopping eating in the afternoon [Paper A, JAMA Internal Medicine | Original Investigation, p. 2], was more effective for weight loss (-6.3 kg) than eating over 12 or more hours (-4.0 kg) [Paper A, Key Points, p. 2]. In contrast, Paper B found no greater weight loss using a TRE window from 12:00 PM to 8:00 PM compared to a consistent meal timing group [Paper B, Discussion, p. 7]. The conflict arises from the different timing of the eating windows, as Paper A specifically tested eTRE [Paper A, JAMA Internal Medicine | Original Investigation, p. 2] while Paper B utilized a later 8-hour window [Paper B, JAMA Internal Medicine | Original Investigation, p. 1].

### Gold Evidence Checklist

- **Gold `evidence_a`:** Abstract (Results); Key Points; Results, 'Weight Loss and Body Composition'; Table 2 (Weight, kg row); Figure 3A; Importance; Discussion (paragraph 2)
- **Gold `evidence_b`:** Abstract (Results, Conclusions); Key Points; Results, 'Weight'; Table 2; Figure 2B-C; Discussion (paragraph 3)

### Retrieved Passages — Paper A

**1. [Paper A, Cardiometabolic Risk Factors, p. 6]** (`pair_02_A_0044`, sim=0.8844)

> Effectiveness of Early Time-Restricted Eating for Weight Loss and Fat Loss in Adults With Obesity   Research Original Investigation   Figure 3. Weight Loss and Body Composition   A Weight loss 2 0 P = .02 P = .007 –2 P = .002 –4 –6 CON + ER eTRE + ER –8 0 2 4 6 8 10 12 14 Week B Fat mass C Fat-free mass D Fat loss/weight loss 0 0 100 80 –2 –2 60 40 –4 –4 20 –6 –6 0 CON + eTRE + CON + eTRE + CON + eTRE + ER ER ER ER ER ER Change, kg Change, kg Change, kg Percentage

**2. [Paper A, JAMA Internal Medicine | Original Investigation, p. 1]** (`pair_02_A_0001`, sim=0.8765)

> JAMA Internal Medicine | Original Investigation  # Effectiveness of Early Time-Restricted Eating for Weight Loss, Fat Loss, and Cardiometabolic Health in Adults With Obesity A Randomized Clinical Trial   Humaira Jamshed, PhD; Felicia L. Steger, PhD; David R. Bryan, MA; Joshua S. Richman, MD, PhD; Amy H. Warriner, MD; Cody J. Hanick, MS; Corby K. Martin, PhD; Sarah-Jeanne Salvy, PhD; Courtney M. Peterson, PhD   **IMPORTANCE** It is unclear how effective intermittent fasting is for losing weight and body fat, and the effects may depend on the timing of the eating window. This randomized trial compared time-restricted eating (TRE) with eating over a period of 12 or more hours while matching weight-loss counseling across groups.   **OBJECTIVE** To determine whether practicing TRE by eating early in the day (eTRE) is more effective for weight loss, fat loss, and cardiometabolic health than eating over a period of 12 or more hours.

**3. [Paper A, JAMA Internal Medicine | Original Investigation, p. 2]** (`pair_02_A_0009`, sim=0.8717)

> Although promising, most trials on TRE are small or single arm or used a weak control group. Therefore, we conducted a weight-loss randomized clinical trial comparing TRE with eating over a window of 12 or more hours, where both groups received identical weight-loss counseling. We tested a version of TRE called early TRE (eTRE), which involves stopping eating in the afternoon and fasting for the rest of the day. Because key circadian rhythms in metabolism—such as insulin sensitivity and the thermic effect of food—peak in the morning, eTRE may confer additional benefits relative to other forms of TRE.<sup>37</sup> We hypothesized a priori that eTRE would be more effective for losing weight and body fat and improving cardiometabolichealththaneatingoverawindowof12ormore hours and that participants would adhere to eTRE about 5 days per week.

**4. [Paper A, Discussion, p. 6]** (`pair_02_A_0050`, sim=0.8655)

> The key finding of this study is that eTRE was more effective for losing weight than eating over a period of 12 or more hours. In our trial, the eTRE group lost an additional 2.3 kg relative to the control group, an approximately 50% improvement in weight loss. For comparison, prior studies are about evenly divided on whether TRE reduces body weight<sup>15,16,21,23,25,43,44,46-53</sup> and are mixed for body fat,<sup>9,11,16,23,34,43,46,49-51,53-56</sup> while studies that shift food intake to the morning and/or earlier in the daytime have more consistently reported weight loss.<sup>57-62</sup> Of note, a somewhat larger study recently published in the _New England Journal of Medicine_ by Liu et al<sup>53</sup> reported that eTRE was not better for losing weight. However, our study had better post hoc statistical power owing to less variability in weight loss. Our 95% CI was narrower than and wholly contained within the other trial’s 95% CI. Therefore, our results are not incompatible

**5. [Paper A, Key Points, p. 2]** (`pair_02_A_0013`, sim=0.8651)

> Key Points  **Question** Is early time-restricted eating more effective than eating over a period of 12 or more hours for losing weight and body fat? **Findings** In a randomized clinical weight-loss trial involving 90 adults with obesity, early time-restricted eating was more effective for losing weight (−6.3 kg) than eating over a window of 12 or more hours (−4.0 kg) but not for losing body fat (−4.7 vs −3.4 kg). In a secondary analysis of completers, early time-restricted eating was more effective for losing weight and body fat. **Meaning** Early time-restricted eating was more effective for weight loss than eating over a window of 12 or more hours; larger studies are needed on fat loss.

### Retrieved Passages — Paper B

**1. [Paper B, JAMA Internal Medicine | Original Investigation, p. 1]** (`pair_02_B_0002`, sim=0.8914)

> **OBJECTIVE** To determine the effect of 16:8-hour time-restricted eating on weight loss and metabolic risk markers.   CME Quiz at jamacmelookup.com and CME Questions page 0   **INTERVENTIONS** Participants were randomized such that the consistent meal timing (CMT) group was instructed to eat 3 structured meals per day, and the time-restricted eating (TRE) group was instructed to eat _ad libitum_ from 12:00 PM until 8:00 PM and completely abstain from caloric intake from 8:00 PM until 12:00 PM the following day.

**2. [Paper B, Key Points, p. 2]** (`pair_02_B_0014`, sim=0.8796)

> **Meaning** Time-restricted eating did not confer weight loss or cardiometabolic benefits in this study.   rie and macronutrient intake or physical activity), and participants received daily reminders about their eating windows through the app. The CMT group was instructed to eat 3 structured meals per day. Snacking between meals was permitted. The TRE group was instructed to eat _ad libitum_ from 12:00 PM until 8:00 PM and completely abstain from caloric intake from 8:00 PM until 12:00 PM the following day (16 hours fast:8 hours eat). Only water and black coffee or tea were permitted outside of the eating widow.

**3. [Paper B, Discussion, p. 7]** (`pair_02_B_0053`, sim=0.8548)

> The TRE is attractive as a weight-loss option in that it does not require tedious, and time-consuming methods such as caloriecounting or adherence to complicated diets. Indeed, we found that self-reported adherence to the TRE schedule was high (Figure 2A); However, in contrast to our hypothesis, there was no greater weight loss with TRE compared with the CMT. In addition, we found among our secondary outcomes that there were few differences between the 2 groups. Specifically:, there were no significant differences in fat mass, fasting insulin, glucose, HbA1C, or blood lipids between the TRE and CMT groups. Mosthumanseatthroughouttheirwakinghours.<sup>12</sup> Weprescribed an 8-hour eating window and did not prescribe calorie or macronutrient guidance so as to offer a simple, realworld recommendation to free-living individuals

**4. [Paper B, Weight, p. 4]** (`pair_02_B_0029`, sim=0.8534)

> CMT indicates consistent meal timing group; TRE, time-restricted eating group. CONSORT flow diagram describing process of participant recruitment, enrollment, randomization, and data analysis. Participants were excluded from participating if they (1) were older than 64 years (n = 5), (2) had a body mass index (calculated as weight in kilograms divided by height in meters squared) less than 27 (n = 348) or greater than 43 (n = 72), (3) did not regularly consume breakfast (n = 566), (4) were unwilling or unable to skip breakfast (n = 761), (5) had a current or past cancer diagnosis (n = 21), (6) were breastfeeding,

**5. [Paper B, JAMA Internal Medicine | Original Investigation, p. 2]** (`pair_02_B_0010`, sim=0.8425)

> Prior small studies in humans with overweight or obesity demonstrate that TRE can result in reduced calorie intake and isassociatedwithadecreaseinbodyweightand/orfatmass.<sup>7-10</sup> We conducted a randomized clinical trial (RCT) designed to determine the effect of TRE on weight and comprehensive metabolic outcomes in overweight and obese patients. We hypothesized that 8-hour TRE prescribed to individuals with overweight and obesity would lead to weight loss and improvements in metabolic markers compared with individuals followingastandard3-meals-per-daydiet(consistentmealtiming [CMT]).


---

## pair_03

- **Query A:** meta-analysis results and tables for alcohol consumption association with overall mortality from cardiovascular disease, incidence and mortality from coronary heart disease and stroke
- **Query B:** nonlinear mendelian randomization results and dose-response estimates for genetic predisposition to alcohol intake and risk of hypertension and coronary artery disease
- **Gold Type:** `methodological_disagreement`
- **Improved RAG Type:** `methodological_disagreement`
- **RAG Claim:** Whether moderate alcohol consumption has a beneficial or harmful effect on the risk of cardiovascular disease.

### Improved RAG Explanation (with citations)

Paper A uses a systematic review and meta-analysis of prospective cohort studies to conclude that moderate alcohol consumption has beneficial effects [Paper A, WHAT THIS STUDY ADDS, p. 10]. In contrast, Paper B employs Mendelian randomization to address confounding and reverse causality in observational epidemiology [Paper B, Introduction, p. 2], finding increased odds ratios for cardiovascular phenotypes including coronary artery disease (1.38) and stroke (1.26) [Paper B, Evaluating Association Shapes, p. 6].

### Gold Evidence Checklist

- **Gold `evidence_a`:** Abstract (Results, Conclusions); Results, 'Primary analyses' and 'Analyses of dose response'; Table 2; Figures 2-4; Results, 'Sensitivity analyses'; Discussion (causation paragraph)
- **Gold `evidence_b`:** Abstract (Results, Conclusions); Results, 'Observational Associations With Cardiovascular Diseases and Lifestyle Factors' and Figure 1; 'Traditional MR' and Table 2; 'Evaluating Association Shapes' and Figure 2; Discussion

### Retrieved Passages — Paper A

**1. [Paper A, ABSTRACT, p. 1]** (`pair_03_A_0003`, sim=0.9227)

> ABSTRACT  Objective To conduct a comprehensive systematic review and meta-analysis of studies assessing the effect of alcohol consumption on multiple cardiovascular outcomes.   Design Systematic review and meta-analysis. Data sources A search of Medline (1950 through September 2009) and Embase (1980 through September 2009) supplemented by manual searches of bibliographies and conference proceedings. Inclusion criteria Prospective cohort studies on the association between alcohol consumption and overall mortality from cardiovascular disease, incidence of and mortality from coronary heart disease, and incidence of and mortality from stroke.   Studies reviewed Of 4235 studies reviewed for eligibility, quality, and data extraction, 84 were included in the final analysis.

**2. [Paper A, Mortality from all causes, p. 7]** (`pair_03_A_0061`, sim=0.8969)

> . Such a reduction in risk is potentially of clinical importance, but consumption of larger amounts of alcohol was associated with higher risks for stroke incidence and mortality. To our knowledge, this systematic review and metaanalysis is the most comprehensive to date. Although roughly similar estimates of lower risk were observed in previous meta-analyses of both coronary heart disease and stroke,<sup>1-8</sup> our review extends the findings by assessing a broader array of relevant cardiovascular outcomes and adding several new important studies. Our review clarifies several discrepancies among prior reports

**3. [Paper A, INTRODUCTION, p. 1]** (`pair_03_A_0006`, sim=0.8966)

> INTRODUCTION  Possible cardioprotective effects of alcohol consumption seen in observational studies continue to be hotly debated in themedical literatureandpopular media. In   the absence of clinical trials, clinicians must interpret these data when answering patients’ questions about taking alcohol to reduce their risk of cardiovascular disease. Systematic reviews and meta-analyses have addressed the association of alcohol consumption with cardiovascular disease outcomes<sup>1-8</sup> but have not uniformly addressed associations between alcohol use and mortality from cardiovascular disease, as well as the incidence and mortality from coronary heart disease and stroke. Additionally, further studies have been published since 2006, when the most recent reviews appeared. The continuing debate on this subject warrants an in depth reassessment of the evidence.

**4. [Paper A, Data sources and searches, p. 3]** (`pair_03_A_0018`, sim=0.8957)

> <mark>RESEARCH</mark>   Table 1 | Details of studies included in meta-analysis of association of alcohol consumption with selected cardiovascular disease outcomes

**5. [Paper A, WHAT THIS STUDY ADDS, p. 10]** (`pair_03_A_0088`, sim=0.8936)

> WHAT THIS STUDY ADDS  This meta-analysis provides a summary of current knowledge regarding alcohol associations with six meaningful clinical end points—cardiovascular disease mortality, coronary heart disease incidence and mortality, stroke incidence and mortality, and all cause mortality   The results confirm the beneficial effects of moderate alcohol consumption and the need to elucidate the underlying pathophysiological mechanisms   quite modest.<sup>10</sup> Visual inspection of our various forest plots and the relative consistency of pooled relative risks across clinical and methodological variables suggest that there is considerable consistency in the relative risk findings across studies and across strata.

### Retrieved Passages — Paper B

**1. [Paper B, Evaluating Association Shapes, p. 6]** (`pair_03_B_0050`, sim=0.88)

> Table 2. Two-Sample Mendelian Randomization Estimates for Associations Between Alcohol Consumption and 6 Cardiovascular Phenotypes<sup>a</sup>   |Cardiovascular phenotype|Odds ratio (95% CI)|_P_value| |---|---|---| |Hypertension|1.28 (1.18-1.39)|1.73 × 10<sup>−9</sup>| |Coronary artery disease|1.38 (1.10-1.74)|6.00 × 10<sup>−3</sup>| |Myocardial infarction|1.37 (1.05-1.78)|2.00 × 10<sup>−2</sup>| |Stroke|1.26 (1.04-1.54)|2.10 × 10<sup>−2</sup>| |Heart failure|1.39 (1.08-1.78)|9.00 × 10<sup>−3</sup>| |Atrial fibrillation|1.24 (1.08-1.44)|3.00 × 10<sup>−3</sup>|

**2. [Paper B, Introduction, p. 2]** (`pair_03_B_0010`, sim=0.8784)

> Efforts to address this complex association through a randomized clinical trial have been met with logistical and ethical challenges, culminating in the discontinuation of a trial of modest alcohol consumption led by the National Institutes of Health.<sup>12</sup> In the absence of a randomized trial, a technique using human genetic data (ie, mendelian randomization [MR]) has enabled assessment for potential causal associations by leveraging naturally occurring genetic variants as unbiased proxies for an exposure (ie, alcohol intake).<sup>13</sup> Given the random allocation of genetic variants at conception, MR obviates concerns of confounding and reverse causality, 2 key limitations of observational epidemiology.

**3. [Paper B, Introduction, p. 2]** (`pair_03_B_0011`, sim=0.8711)

> Prior genetic analyses using an MR approach have provided evidence to suggest a causal link between alcohol consumption and increased risk of cardiovascular disease.<sup>14-17</sup> However, traditional methods in MR often presume linearity and may therefore be limited in their assessments of relative risks across levels of alcohol intake, which have the potential to inform public health decisions around quantitative risk thresholds.<sup>18,19</sup> Indeed, the paucity of quantitative data focused on the consequences of moderate alcohol consumption (ie, 1 vs 2 drinks per day) has contributed to variable public health recommendations on low-risk drinking around the world and to the US Department of Agriculture (USDA) maintaining its long-standing, sex-specific recommendations of fewer than 15 drinks per week for men and fewer than 8 drinks per week for women in the 2020-2025 Dietary Guidelines for Americans.<sup>8,20-22</sup> More recently, emerging techniques in nonlinear MR (NLMR)

**4. [Paper B, Conclusions, p. 11]** (`pair_03_B_0084`, sim=0.8705)

> **17** . Lankester J, Zanetti D, Ingelsson E, Assimes TL. Alcohol use and cardiometabolic risk in the UK Biobank: a mendelian randomization study. _bioRxiv_ [. Preprint posted online November 10, 2020. doi:10.1101/2020.11.](https://dx.doi.org/10.1101/2020.11.10.376400) [10.376400](https://dx.doi.org/10.1101/2020.11.10.376400) **18** . Staley JR, Burgess S. Semiparametric methods for estimation of a nonlinear exposure-outcome relationship using instrumental variables with application to mendelian randomization. _Genet Epidemiol_ . 2017;41(4):341-352. [doi:10.1002/gepi.22041](https://dx.doi.org/10.1002/gepi.22041)   **19** . Marios A, Qi G, Bhatt DL, et al. A linear and non-linear mendelian randomization analysis of the association between diastolic blood pressure and cardiovascular events: the J curve revisited. _Circulation_ . 2021;143(9): [895-906. doi:10.1161/CIRCULATIONAHA.120.049819](https://dx.doi.org/10.1161/CIRCULATIONAHA.120.049819)

**5. [Paper B, Abstract, p. 1]** (`pair_03_B_0003`, sim=0.8702)

> **DESIGN, SETTING, AND PARTICIPANTS** This cohort study used the UK Biobank (2006-2010, follow-up until 2016) to examine confounding in epidemiologic associations between alcohol intake and cardiovascular diseases. Using both traditional (ie, linear) and nonlinear mendelian randomization, potential associations between alcohol consumption and cardiovascular diseases (eg, hypertension and coronary artery disease) as well as corresponding association shapes were assessed. Data analysis was conducted from July 2019 to January 2022.   **EXPOSURES** Genetic predisposition to alcohol intake.   **MAIN OUTCOMES AND MEASURES** The association between alcohol consumption and cardiovascular diseases, including hypertension, coronary artery disease, myocardial infarction, stroke, heart failure, and atrial fibrillation.
