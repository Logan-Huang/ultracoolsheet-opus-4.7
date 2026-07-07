# Column Information: UltracoolSheet - AgeValues.csv

**File:** `UltracoolSheet - AgeValues.csv`
**Format:** csv
**Reader:** pandas
**Rows:** 286
**Columns:** 9

| Column | Description | Units | Type |
|--------|-------------|-------|------|
| `age_category_name` | List of age categories, which can be based on stellar membership (in moving group or star-forming region), spectroscopic gravity, companionship with another object with an age estimate, or a general assignment to the Field. Note that objects categorized as "Field" are assigned the Dupuy & Liu 2017 age distribution for ultracool dwarfs, which is derived from high-precision dynamical masses for a sample of binaries within 40 pc.   Field objects at larger distances may better be described by a slightly different (older) age distribution.)    When individual objects that are companions are listed here, the name of the ultracool companion itself is given, not the age of the primary star.   This field corresponds to the lookup table used by age_category in the Main tab. [These names must never contain "?" or "!" given the way in which these characters are used by age_gyr_formula in the Main tab.] | — | `str` |
| `age_type` | Method used to establish the age of the age_category_name.      "region" = from the stellar association    "gravity" = spectroscopic gravity    "hoststar" =  from the host star    "dynmass" = from a dynamical mass combined with substellar cooling models    "none" = a literature search was performed for age information but nothing was found. | — | `str` |
| `age_gyr` | Median/average of the age range | Gyr | `float64` |
| `age_upp_err` | Upper error bar (or upper range for 68% confidence limit) | Gyr | `float64` |
| `age_low_err` | Lower error bar (or lower range for 68% confidence limit) | Gyr | `float64` |
| `age_range_type` | Age distribution type, either "normal" or "uniform" or "single_value".  (If not specified in the literature analysis, typically uniform is assigned here.) | — | `str` |
| `ref_age` | Reference(s) for the age information | — | `str` |
| `age_notes` | Notes about the age information | — | `str` |
| `age_not_used` | A note to indicate if the tabulated age information for an object is not used by age_category in the Main tab, because it is superseded by membership in a stellar association. | — | `str` |

## Notes

- Source: raw-data/UltracoolSheet - AgeValues.csv
- Descriptions and units enriched from raw-data/UltracoolSheet - README.csv (tab: AgeValues).
- UltracoolSheet sentinel handling: `null` and `NaN` treated as missing (pandas NA).
- String columns display as `str` (pandas object dtype).
