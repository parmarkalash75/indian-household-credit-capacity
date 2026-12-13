# Step 0b: Unpacking the data and checking nothing is missing

All numbers below were counted from the downloaded files. None are estimates.

## What we did
1. Confirmed the downloaded file is complete: HCES_Data_2023-24_Csv.zip is 256,315,433 bytes, which is exactly the 244.44 MB shown on the MoSPI download button.
2. Ran a built-in zip integrity test: "No errors detected".
3. Unpacked the 15 CSV files into `raw/hces_2023_24/csv/` (about 3.5 GB unpacked). The original .zip is kept untouched next to it.
4. Counted rows and columns in every file and compared them with MoSPI's data dictionary.
5. Confirmed all 8 documentation files are in `raw/documentation/`.

## Result: all 15 files match MoSPI exactly
"Rows" excludes the header line.

| File | Rows we counted | Rows MoSPI lists | Columns we counted | Columns MoSPI lists | Match |
|---|---|---|---|---|---|
| LEVEL - 01 (Section 1 and 1_1) | 261,953 | 261,953 | 21 | 21 | Yes |
| LEVEL - 02 (Section 3) | 1,107,221 | 1,107,221 | 36 | 36 | Yes |
| LEVEL - 03 | 261,953 | 261,953 | 40 | 40 | Yes |
| LEVEL - 04 (Section 4_1) | 261,953 | 261,953 | 38 | 38 | Yes |
| LEVEL - 05 (Sec 5 6) | 12,754,437 | 12,754,437 | 25 | 25 | Yes |
| LEVEL - 06 (Section 7) | 1,757,264 | 1,757,264 | 23 | 23 | Yes |
| LEVEL - 07 (Section 4_2) | 261,953 | 261,953 | 47 | 47 | Yes |
| LEVEL - 08 (Section 8_1) | 1,499,971 | 1,499,971 | 25 | 25 | Yes |
| LEVEL - 09 (Section 9 10 11) | 8,259,120 | 8,259,120 | 21 | 21 | Yes |
| LEVEL - 10 (Section 12) | 829,310 | 829,310 | 25 | 25 | Yes |
| LEVEL - 11 (Section 4_3) | 261,953 | 261,953 | 59 | 59 | Yes |
| LEVEL - 12 (Section 13) | 4,707,351 | 4,707,351 | 22 | 22 | Yes |
| Level - 13 (Section 14) | 4,951,749 | 4,951,749 | 27 | 27 | Yes |
| LEVEL - 14 (Section A1,B1 C1) | 8,296,569 | 8,296,569 | 22 | 22 | Yes |
| LEVEL - 15 (Section 1_1, A2,B2 C2) | 1,047,812 | 1,047,812 | 28 | 28 | Yes |

Rural/urban split in LEVEL - 01, using the "Sector" column: Sector 1 = 154,357 households, Sector 2 = 107,596 households. These equal MoSPI's published rural (1,54,357) and urban (1,07,596) sample counts, so Sector 1 = rural and Sector 2 = urban.

The last column of LEVEL - 01 is "Multiplier": the survey weight we will use in Step 1.

## Why
A check before analysis catches a broken download or the wrong file early, when it costs five minutes instead of a week. Matching both the row counts and the rural/urban split against MoSPI's own figures shows we hold the complete, official dataset.

## Alternatives considered
- **Skip the check and go straight to averages.** Faster, but if a file was cut short, the averages would be quietly wrong and we wouldn't know why.
- **Open the files in Excel to check.** Excel stops at 1,048,576 rows, so it cannot even open 9 of the 15 files fully. Counting in code is the only reliable way.

## Problems and fixes
- **MoSPI's general guide said .rar; the site gave .zip.** We followed the site.
- **File names contain spaces and odd double spaces (e.g. "Sec 5  6").** We kept the original names in raw/. Later steps will copy what we need into data/ with simple names.
- **Unpacked size is about 3.5 GB.** Allow about 4 GB of free disk space.
