# AstroDB Schema Match: UltracoolSheet - AgeValues.csv

**Source file:** `raw-data/UltracoolSheet - AgeValues.csv`
**UltracoolSheet tab:** AgeValues
**Columns:** 9

| Input Column | Description | Units | Type | DB Table | DB Field | Confidence | Notes |
|---|---|---|---|---|---|---|---|
| `age_category_name` | List of age categories, which can be based on stellar membership (in moving group or star-forming region), spectroscopic gravity, companionship with another object with an age estimate, or a general assignment to the Field. Note that objects categorized as "Field" are assigned the Dupuy & Liu 2017 age distribution for ultracool dwarfs, which is derived from high-precision dynamical masses for a sample of binaries within 40 pc.   Field objects at larger distances may better be described by a slightly different (older) age distribution.)    When individual objects that are companions are listed here, the name of the ultracool companion itself is given, not the age of the primary star.   This field corresponds to the lookup table used by age_category in the Main tab. [These names must never contain "?" or "!" given the way in which these characters are used by age_gyr_formula in the Main tab.] | — | `str` | AgeCategoryList | `age_category_name` | 🟣 Proposed (new table) | PK of new lookup table. |
| `age_type` | Method used to establish the age of the age_category_name.      "region" = from the stellar association    "gravity" = spectroscopic gravity    "hoststar" =  from the host star    "dynmass" = from a dynamical mass combined with substellar cooling models    "none" = a literature search was performed for age information but nothing was found. | — | `str` | AgeCategoryList | `age_type` | 🟣 Proposed (new table) | Category: 'general'/'YMG'/etc. |
| `age_gyr` | Median/average of the age range | Gyr | `float64` | AgeCategoryList | `age_gyr` | 🟣 Proposed (new table) | Central age in Gyr. |
| `age_upp_err` | Upper error bar (or upper range for 68% confidence limit) | Gyr | `float64` | AgeCategoryList | `age_upp_err` | 🟣 Proposed (new table) | Upper 1-sigma error (Gyr). |
| `age_low_err` | Lower error bar (or lower range for 68% confidence limit) | Gyr | `float64` | AgeCategoryList | `age_low_err` | 🟣 Proposed (new table) | Lower 1-sigma error (Gyr). |
| `age_range_type` | Age distribution type, either "normal" or "uniform" or "single_value".  (If not specified in the literature analysis, typically uniform is assigned here.) | — | `str` | AgeCategoryList | `age_range_type` | 🟣 Proposed (new table) | 'normal' or 'uniform'. |
| `ref_age` | Reference(s) for the age information | — | `str` | AgeCategoryList | `reference` | 🟣 Proposed (new table) | FK -> Publications.reference. |
| `age_notes` | Notes about the age information | — | `str` | AgeCategoryList | `notes` | 🟣 Proposed (new table) | Free-form notes. |
| `age_not_used` | A note to indicate if the tabulated age information for an object is not used by age_category in the Main tab, because it is superseded by membership in a stellar association. | — | `str` | AgeCategoryList | `not_used` | 🟣 Proposed (new table) | Flag for entries retained but not adopted. |

## Summary

- **Proposed (new table)**: 9

## Proposed Schema Additions

| Input Column | Proposed Table | Proposed Field | Unit | Datatype | Description |
|---|---|---|---|---|---|
| age_category_name | AgeCategoryList | age_category_name | — | str | List of age categories, which can be based on stellar membership (in moving group or star-forming region), spectroscopic gravity, companionship with another object with an age estimate, or a general assignment to the Field. Note that objects categorized as "Field" are assigned the Dupuy & Liu 2017 age distribution for ultracool dwarfs, which is derived from high-precision dynamical masses for a sample of binaries within 40 pc.   Field objects at larger distances may better be described by a slightly different (older) age distribution.)    When individual objects that are companions are listed here, the name of the ultracool companion itself is given, not the age of the primary star.   This field corresponds to the lookup table used by age_category in the Main tab. [These names must never contain "?" or "!" given the way in which these characters are used by age_gyr_formula in the Main tab.] |
| age_type | AgeCategoryList | age_type | — | str | Method used to establish the age of the age_category_name.      "region" = from the stellar association    "gravity" = spectroscopic gravity    "hoststar" =  from the host star    "dynmass" = from a dynamical mass combined with substellar cooling models    "none" = a literature search was performed for age information but nothing was found. |
| age_gyr | AgeCategoryList | age_gyr | Gyr | float64 | Median/average of the age range |
| age_upp_err | AgeCategoryList | age_upp_err | Gyr | float64 | Upper error bar (or upper range for 68% confidence limit) |
| age_low_err | AgeCategoryList | age_low_err | Gyr | float64 | Lower error bar (or lower range for 68% confidence limit) |
| age_range_type | AgeCategoryList | age_range_type | — | str | Age distribution type, either "normal" or "uniform" or "single_value".  (If not specified in the literature analysis, typically uniform is assigned here.) |
| ref_age | AgeCategoryList | reference | — | str | Reference(s) for the age information |
| age_notes | AgeCategoryList | notes | — | str | Notes about the age information |
| age_not_used | AgeCategoryList | not_used | — | str | A note to indicate if the tabulated age information for an object is not used by age_category in the Main tab, because it is superseded by membership in a stellar association. |
