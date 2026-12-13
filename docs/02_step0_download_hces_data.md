# Step 0: Getting the HCES 2023-24 data

How to get the same data used here. Site details were checked on microdata.gov.in on 5 Dec 2026. If a button label has changed, look for the closest match.

---

## How to download it

### A1. Create a free account (one time only)
1. Open https://microdata.gov.in/NADA/index.php/catalog/237 in your browser. This is the page titled **"Household Consumption Expenditure Survey: 2023-24"** (reference ID DDI-IND-MOSPI-NSS-HCES23-24).
2. Under **"Login to access data"**, click **Register**.
3. Fill in: **First Name**, **Last Name**, **Email Address**, **Country** (pick India), **Password**, **Password Confirm**, then type the text from the picture into **"Type the text in the box"**. Submit.
4. Go to your email inbox. MoSPI sends an activation link from **webunit.diid@mospi.gov.in**. Check Spam/Promotions if it is not there. Click the link. Your login only works after this.

### A2. Log in and request the dataset
5. Go back to the catalog 237 page and click **Login**. Enter your email and password and the captcha (the captcha is mandatory).
6. Click the **Get Microdata** tab (or button).
7. A short application form appears. Fill it in honestly. For the purpose, something like: *"Personal academic portfolio project: estimating household affordability of small monthly loan repayments using HCES 2023-24. Results will be aggregated; no household will be identified."*
8. Tick the box agreeing to the data access terms and click **Submit**. MoSPI's own guide describes no waiting period or fee after this, so the download links should appear straight away. If instead it says "pending approval", wait for MoSPI's email.

### A3. Download
9. The Get Microdata tab lists five versions of the same data (CSV, JSON, SAS, Stata, SPSS), each a .zip. Click **Download [ZIP, 244.44 MB]** next to **HCES_Data_2023-24_Csv.zip** only. (the files are .zip, not .rar as MoSPI's older general guide said.)
10. Also open the **Downloads / Related Materials** tab on the same catalog page and download these documents (they are free, no login needed). The names below are exactly as shown on the site:
    - Layout_HCES 2023-24.xlsx (tells us what every column means; most important)
    - Readme_HCES2023.docx
    - Survey_methodology_and_Estimation_Procedure.pdf (explains the weights)
    - Rider_for_users_of_unit_level_data_of_HCES.pdf (rules for using the data; read it once)
    - HCES_2023_24_Imputation_Rate.xlsx
    - tabulation_state_code.xlsx
    - HCES2023-24_Vol_II-2.pdf
    - Objective_of_HCES.pdf

### A4. Where to put the files
11. In the project folder, create `raw/hces_2023_24/` and `raw/documentation/`. Put **HCES_Data_2023-24_Csv.zip** in the first and the **8 documents** in the second.
12. Do **not** rename or open-and-save the .zip or the Excel files. Keep them exactly as downloaded; the scripts unpack and check them (see docs/03).

Final layout:
```
indian-household-credit-capacity/
  raw/
    hces_2023_24/      <- HCES_Data_2023-24_Csv.zip (and later its unpacked files)
    documentation/     <- the 8 MoSPI documents
  data/  src/  docs/  outputs/
```

### What should be inside
The site's data dictionary lists 15 data files, called "levels" (one row per household, per person, or per item bought). docs/03 checks the row counts against this list after unpacking:

| Level (file name on site) | Rows listed on site |
|---|---|
| LEVEL - 01 (Section 1 and 1_1) | 261,953 |
| LEVEL - 02 (Section 3) | 1,107,221 |
| LEVEL - 03 | 261,953 |
| LEVEL - 04 (Section 4_1) | 261,953 |
| LEVEL - 05 (Sec 5 6) | 12,754,437 |
| LEVEL - 06 (Section 7) | 1,757,264 |
| LEVEL - 07 (Section 4_2) | 261,953 |
| LEVEL - 08 (Section 8_1) | 1,499,971 |
| LEVEL - 09 (Section 9 10 11) | 8,259,120 |
| LEVEL - 10 (Section 12) | 829,310 |
| LEVEL - 11 (Section 4_3) | 261,953 |
| LEVEL - 12 (Section 13) | 4,707,351 |
| Level - 13 (Section 14) | 4,951,749 |
| LEVEL - 14 (Section A1, B1 C1) | 8,296,569 |
| LEVEL - 15 (Section 1_1, A2, B2 C2) | 1,047,812 |

261,953 is the household count MoSPI publishes for the survey, so this is the right dataset. The zip is about 244 MB.

---
