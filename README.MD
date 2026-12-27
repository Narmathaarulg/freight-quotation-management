# Freight Pricing & Quotation Management

An independent portfolio prototype using sample data. It is not a company project or a live system.

## Problem
Sales teams that quote from spreadsheets can use an expired rate or miscalculate the total.

## Workflow
Enquiry → Rate check → Surcharges → Margin check → Approval → Quotation

## Business rules
| ID | Requirement | Built |
|---|---|---|
| FR-01 | Show only rates valid on the shipping date | Yes |
| FR-02 | Do not allow a quotation with an expired rate | Yes |
| FR-03 | Only the pricing team can add or update rates | No (no login yet) |
| FR-04 | Alert the pricing team 7 days before a rate expires | No |
| FR-05 | Discounts above 10% need manager approval | Yes |
| FR-06 | Reject negative discounts | Yes |
| FR-07 | Accept only discounts from 0 to 100 | Yes |
| FR-08 | Margin below 10% needs manager approval | Yes |

Total = base rate − discount on base rate + fuel surcharge + THC

Margin % = (total − cost price) ÷ total × 100

If no valid rate exists, the enquiry is marked "With Pricing Analyst".

## Tech stack
FastAPI, MySQL, HTML and JavaScript

## How to run
1. Run `schema.sql` in MySQL (new setup only).
2. `pip install fastapi uvicorn mysql-connector-python`
3. In PowerShell: `$env:DB_PASSWORD='your_password'` (assumes the MySQL user is `root`)
4. `python -m uvicorn main:app --reload`
5. Open http://127.0.0.1:8000/app

## Test results
Route: Chennai → Singapore, 20FT. Shipping date 15-01-2027 unless stated.

| Test | Expected | Result |
|---|---|---|
| Valid date | January rate (500) used, not the old 450 | Pass |
| Shipping date 10-02-2027 | No valid rate; enquiry goes to pricing analyst | Pass |
| Discount 5% | $675, Approved | Pass |
| Discount 10% (margin 7.7%) | $650, Pending Approval | Pass |
| Discount 15% | $625, Pending Approval | Pass |
| Manager approves | Approved | Pass |
| Approve the same quotation again | Blocked (409) | Pass |
| Manager rejects | Rejected | Pass |
| Price snapshot | Base, fuel and THC saved with quotation | Pass |
| Valid enquiry | Saved as Rate Found | Pass |
| Discount -5 | Not accepted | Not run |
| Discount 101 | Not accepted | Not run |
| Shipping date 31-01-2027 | Rate found | Not run |

## Future improvements
- Role-based login (at present anyone can approve)
- Screen for the pricing team to add and update rates
- Expiry alerts
- Link each quotation to its enquiry