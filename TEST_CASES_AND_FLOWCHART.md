# Flowchart & Test Cases — Sahulat Booking Cost Estimator

## Program Flowchart
```text
[Start]
   |
   v
[Choose Track: 1. Python Tool Track]
   |
   v
[Load sahulat_bookings.json (Safe try/except)]
   |
   v
[Show Menu: 1. Add | 2. View | 3. Exit] <-------------------+
   |                  |                  |                  |
   |--(1. Add)--------+                  |                  |
   |   |                                 |                  |
   |   v                                 |                  |
   | [Input Service & Cancel Hours]      |                  |
   |   |                                 |                  |
   |   v                                 |                  |
   | [Valid?] --No--> [Print Error] -----+                  |
   |   |                                                    |
   |  Yes                                                   |
   |   |                                                    |
   |   v                                                    |
   | [Calculate PKR Range & Late Fee (<12h = 20%)]          |
   |   |                                                    |
   |   v                                                    |
   | [Append to List & Save to JSON] -----------------------+
   |                                                        |
   |--(2. View) --> [Display Saved Estimates] --------------+
   |
   |--(3. Exit) --> [Save JSON] --> [End]
