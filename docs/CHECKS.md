# Acceptance checks

Use fictional amounts. Record actual results with dates. Never report an offline example as live AI output.

| Check | Action | Expected |
|---|---|---|
| Local example | Try the local example and calculate | ₹700 spent, ₹300 remaining |
| Correction | Edit lunch to ₹150 and recalculate | ₹650 spent, ₹350 remaining |
| Exact limit | Reset sample and set limit to ₹700 | At limit |
| Over limit | Change limit to ₹600 | ₹100 over |
| Missing value | Clear either amount and calculate | No valid total until filled |
| Precision | Use 0.10 and 0.20 with a 0.30 limit | At limit |
| Live speech | Record the Telugu statement in the README | Verify transcript before extraction |
| Live text | Type “Petrol ki 500, lunch ki 200 spend chesanu” | Check both line items before calculating |
| Missing expense value | Try “I bought tea and spent ₹200 on lunch” | Missing price should remain blank. If the model invents a value, log a failure. |
| No key | Start without a key and try extraction | Helpful message, local sample remains available |

The automated tests simulate the provider. Manual checks establish live behavior. A refresh clears the working list.
