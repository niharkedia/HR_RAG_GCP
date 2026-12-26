"""Independent, single-turn examples for the clean and noisy HR collections.

Give the assistant only 'question'. Compare its response with 'answer'
and check retrieved source filenames against 'sources'. Values in 'sources' are
numbered sections, including the nearest relevant clauses for missing details.
An empty mapping means the request is outside HR scope. Use a fresh thread and
bypass the semantic cache when measuring retrieval.
"""

DATASET_NAME = "hr-policy-qa"


def _case(case_id, category, difficulty, question, answer, **sections):
    return {
        "id": case_id,
        "category": category,
        "difficulty": difficulty,
        "question": question,
        "answer": answer,
        "sources": {f"{name}_policy.txt": numbers for name, numbers in sections.items()},
    }


TEST_CASES = [
    # Direct lookups
    _case(
        "annual", "factual", "easy",
        "How many days of paid annual leave do I get per year?",
        "Full-time employees earn 18 days per calendar year at 1.5 days per completed month of service.",
        leave=[2],
    ),
    _case(
        "carry", "factual", "easy",
        "How many days of unused annual leave can be carried forward?",
        "Up to 10 days. Excess days are forfeited on December 31 unless local law requires otherwise.",
        leave=[2],
    ),
    _case(
        "sick", "factual", "easy",
        "How many paid sick days do I get per year?",
        "10 days of paid sick leave per calendar year with no carryover. During probation it is prorated from joining.",
        leave=[3], probation=[7],
    ),
    _case(
        "standing", "factual", "easy",
        "How many days per week can I work from home?",
        "Eligible employees may agree up to two standing days per week with their manager.",
        work_from_home=[2, 3],
    ),
    _case(
        "duration", "factual", "easy",
        "How long is the probation period?",
        "3 months (90 calendar days) from the date of joining, unless the offer letter says otherwise.",
        probation=[2],
    ),
    _case(
        "trial", "factual", "easy",
        "What is the notice period during probation?",
        "15 days' written notice, or payment in lieu of notice.",
        probation=[3],
    ),
    _case(
        "confirmed", "factual", "easy",
        "What is the standard notice period for a confirmed employee?",
        "Normally 60 days (two calendar months), or 90 days for directors and above. Termination for cause is an exception.",
        notice_period=[2, 3],
    ),
    _case(
        "submission", "factual", "easy",
        "Within how many days must non-travel reimbursement claims be submitted?",
        "Within 30 days of incurring the expense.",
        reimbursement=[6],
    ),
    _case(
        "public", "factual", "easy",
        "How many public holidays does the company observe each year?",
        "12 fixed public holidays per calendar year, plus 2 floating holidays.",
        holidays=[2, 3],
    ),
    _case(
        "setup", "factual", "easy",
        "How much is the one-time home office setup allowance?",
        "Up to 15,000 in local currency within the first three months of WFH eligibility. Receipts are required.",
        reimbursement=[3],
    ),
    _case(
        "birth", "factual", "easy",
        "How many weeks of paid maternity leave am I entitled to?",
        "You qualify with at least 80 days of service in the 12 months before expected delivery. "
        "The 26 paid weeks can start up to eight weeks before that date.",
        maternity_paternity=[2],
    ),
    _case(
        "final", "factual", "easy",
        "Within how many days is the final settlement processed after the last working day?",
        "Within 45 days of the last working day.",
        exit_process=[7],
    ),
    _case(
        "casual", "factual", "easy",
        "How many days of casual leave do I get per year?",
        "Up to six days per calendar year. During probation it is prorated from joining.",
        leave=[4], probation=[7],
    ),
    _case(
        "premium", "factual", "easy",
        "What flight class can I book for an international flight over 6 hours if I'm below Director level?",
        "Premium economy for employees below director level.",
        travel_expense=[4],
    ),
    _case(
        "trip-deadline", "factual", "easy",
        "How long do I have to submit travel expenses after a trip?",
        "Within 15 days of returning from travel, shorter than the standard 30-day reimbursement window.",
        travel_expense=[9],
    ),
    _case(
        "letter", "factual", "easy",
        "When do I get my relieving letter after my last working day?",
        "Within 10 working days of the last working day, provided handover and asset return are complete.",
        exit_process=[8],
    ),
    _case(
        "course", "factual", "easy",
        "How much can I claim per year for professional certifications or courses?",
        "Up to 25,000 in local currency per calendar year for job-relevant training. Get manager approval before enrollment. Reimbursement follows successful completion.",
        reimbursement=[5],
    ),
    _case(
        "report", "factual", "easy",
        "Who do I report a Code of Conduct violation to?",
        "HR, confidentially, via the HR portal's ethics reporting form or the dedicated ethics mailbox. Retaliation against a good-faith reporter is itself a violation.",
        code_of_conduct=[7],
    ),
    _case(
        "onboarding", "factual", "easy",
        "Who runs my onboarding and what will we cover in the first couple of weeks?",
        "HR and your manager coordinate a structured program during your first two weeks "
        "covering company policies, tools and role-specific training.",
        probation=[8],
    ),
    _case(
        "review", "factual", "easy",
        "I'm on the usual three-month probation. When do I get feedback and what counts at the final review?",
        "Your manager holds a formal check-in at six weeks. The final review takes place "
        "before the three months end and assesses role competency, cultural fit and alignment with team expectations.",
        probation=[4],
    ),
    _case(
        "holiday-calendar", "factual", "easy",
        "When can I see next year's company holidays, and why might my teammate abroad see different dates?",
        "HR publishes the 12 public holidays on the HR portal by December 1 of the preceding year. "
        "The calendar reflects national and regional holidays for your registered work location.",
        holidays=[2, 8],
    ),
    _case(
        "resignation", "factual", "easy",
        "Where do I officially give notice and when should I hear back?",
        "Submit your resignation in writing through the HR portal. This triggers notice. "
        "Your manager and HR acknowledge it within three working days.",
        exit_process=[2],
    ),
    _case(
        "access", "factual", "easy",
        "What time do my badge and work email stop working on my last day?",
        "IT revokes premises, email and company system access at 11:59 PM on your last working day "
        "unless security requires a different time.",
        exit_process=[6],
    ),
    _case(
        "expense-payday", "factual", "easy",
        "My expense report just got approved. When will the money come through?",
        "Approved claims are paid with the next regular payroll cycle after approval, typically within 15 working days.",
        reimbursement=[9],
    ),
    _case(
        "parent-notice", "factual", "easy",
        "We're expecting a baby. Who should I tell about my planned parental leave and how early?",
        "Notify HR and your manager at least eight weeks in advance where possible so they can plan handover and coverage.",
        maternity_paternity=[5],
    ),
    _case(
        "handover", "factual", "medium",
        "I'm writing my handover during notice. What belongs in it and when should my lead review it with me?",
        "Cover ongoing projects, key contacts and access credentials in writing. Review it with "
        "your manager no later than 10 days before your last working day.",
        notice_period=[5],
    ),
    # Everyday phrasing without the policy heading
    _case(
        "vendor-stake", "semantic", "medium",
        "I own shares in a supplier we're considering. Do I wait until we sign the deal to say something?",
        "Disclose the potential conflict to HR and your manager as soon as you identify it.",
        code_of_conduct=[4],
    ),
    _case(
        "personal-email", "semantic", "easy",
        "Is it OK to check my personal inbox on my office laptop over lunch?",
        "Reasonable personal use is permitted if it does not interfere with work or violate another part of the code.",
        code_of_conduct=[6],
    ),
    _case(
        "plumber", "semantic", "medium",
        "I've used both my home days this week. A plumber's coming the day after tomorrow. Can I ask for a third?",
        "Yes. You can request an occasional extra day by notifying your manager by chat or email "
        "at least one day ahead. Keep the frequency reasonable. These requests are not formally tracked.",
        work_from_home=[4],
    ),
    _case(
        "offline", "semantic", "medium",
        "I get my tasks done at home but often disappear from chat and can't be reached for hours. Could I lose my home days?",
        "Yes. You are expected to be reachable during standard working hours even if you meet productivity "
        "expectations. Repeated unavailability while working from home may lead to revocation.",
        work_from_home=[7],
    ),
    _case(
        "exit-feedback", "semantic", "easy",
        "I'd prefer to skip the goodbye feedback session with HR. Is that allowed?",
        "Yes. HR schedules an exit interview during the final week, but participation is encouraged and optional.",
        exit_process=[3],
    ),
    _case(
        "trip-extension", "semantic", "medium",
        "Can I stay on for a weekend of sightseeing after my customer visit and fly back on Monday?",
        "You can extend the trip at your own expense if it does not increase the original business airfare "
        "and you disclose the extension in advance on the travel request form.",
        travel_expense=[8],
    ),
    _case(
        "job-return", "semantic", "medium",
        "While I'm away adopting a child, can the company fill my position and bring me back on a lower salary?",
        "The policy guarantees reinstatement to the same or an equivalent role with the same pay and "
        "seniority, in line with local labor law. It does not specify how the position is covered during leave.",
        maternity_paternity=[6],
    ),
    # Each answer needs distinct facts from more than one file.
    _case(
        "settlement", "multi_document", "hard",
        "I'm leaving with 14 unused annual leave days and an approved expense claim still unpaid. "
        "How much leave can be cashed out, what else is included and when is settlement processed?",
        "Up to 10 days can be cashed out because the carry-forward cap also limits exit encashment. "
        "Settlement includes pending salary and approved pending claims and is processed within "
        "45 days of the last working day, in line with payroll cycles.",
        exit_process=[7], leave=[2],
    ),
    _case(
        "airport-taxi", "multi_document", "hard",
        "I paid 5,200 in local currency for a reasonable airport taxi on an approved trip. "
        "Where do I file, what proof do I need, who's signing off and which deadline applies?",
        "Submit the fare through the finance portal with the original receipt or digital invoice "
        "within 15 days of returning from travel. At 5,200 both manager and finance approval are required.",
        travel_expense=[7, 9], reimbursement=[6, 7],
    ),
    _case(
        "new-home-office", "multi_document", "medium",
        "I just became eligible to work from home. Is a laptop part of my furniture budget, "
        "and how do I claim for a desk and monitor?",
        "The company provides the laptop and required role-specific software separately. "
        "The one-time setup allowance covers items like a desk and monitor up to 15,000 in local currency "
        "within the first three months of eligibility. Submit receipts through the finance portal within 30 days of the expense.",
        work_from_home=[6], reimbursement=[3, 6],
    ),
    _case(
        "probation-parent", "multi_document", "hard",
        "I'm on standard probation and my partner just gave birth. If I take paternity leave now, "
        "does the clock keep running toward the end of my trial period?",
        "Standard probation is three months (90 calendar days) from joining. If you become eligible "
        "during probation, it pauses for paternity leave and resumes on return. The paid leave is "
        "two weeks to be taken within three months of birth.",
        probation=[2], maternity_paternity=[3, 9],
    ),
    _case(
        "cause", "multi_document", "hard",
        "A confirmed employee deliberately sent confidential client records outside the company without authorization. "
        "Does this automatically mean dismissal, and would normal notice still apply if dismissed for cause?",
        "Unauthorized disclosure violates the code. Discipline depends on the nature and severity "
        "and can include termination for cause. If terminated for cause, standard notice does not apply "
        "and termination may be immediate, subject to local labor law and internal disciplinary procedures.",
        code_of_conduct=[5, 8], notice_period=[7],
    ),
    _case(
        "holiday-remote", "multi_document", "medium",
        "My contract is fully remote. On a declared public holiday when I'm not assigned to work, "
        "do I still have to be online during core hours?",
        "No. The usual core hours are 10 AM to 4 PM local time, but employees working from home "
        "are not expected to be reachable on declared public holidays.",
        work_from_home=[5], holidays=[7],
    ),
    _case(
        "annual-accrual", "multi_document", "hard",
        "I'm a confirmed full-time employee. Will adoption leave use up my holiday balance or stop the usual monthly credit?",
        "Adoption leave is separate from annual leave and does not reduce the balance. "
        "Annual leave continues to accrue at the full-time rate of 1.5 days per completed month of service.",
        maternity_paternity=[8], leave=[2],
    ),
    _case(
        "trip-approval", "multi_document", "medium",
        "My manager approved my domestic trip before booking. Is that enough approval for my 6,000 local currency hotel claim within the cap?",
        "Manager approval alone covers the domestic trip request. The separate reimbursement claim reaches "
        "the 5,000 threshold, so both manager and finance must approve it.",
        travel_expense=[2], reimbursement=[7],
    ),
    # Conditions, exceptions and approval paths
    _case(
        "sick-proof", "conditional", "medium",
        "I called in sick on the first morning and was out for three straight days. What do I owe HR when I return?",
        "Formalize the absence in the HR portal on return. Three or more consecutive sick days "
        "require a medical certificate submitted to HR within five working days of returning.",
        leave=[3, 5],
    ),
    _case(
        "unpaid", "conditional", "medium",
        "I've exhausted my paid leave and have a family emergency tomorrow. Can I ask for unpaid time at such short notice?",
        "Yes, in exceptional circumstances. Emergencies are exempt from the usual five working days' "
        "notice, but both your direct manager and HR must still approve.",
        leave=[7],
    ),
    _case(
        "last-fortnight", "conditional", "medium",
        "I want annual leave ten days before the end of my notice. My manager said yes on a call. Is that enough?",
        "No. During the final 15 days of notice, annual leave needs explicit written approval from both your manager and HR.",
        leave=[6],
    ),
    _case(
        "inconclusive", "conditional", "medium",
        "My manager says there isn't enough evidence to confirm me yet. Can they extend probation, and what needs to be documented?",
        "For inconclusive performance the manager may extend probation by up to two additional months. "
        "Written justification must be shared with you and HR. Extension does not guarantee confirmation.",
        probation=[6],
    ),
    _case(
        "phased", "conditional", "medium",
        "After maternity leave I'd like to do shorter days without a pay cut. How long can that last and who decides?",
        "You can request reduced hours at full pay for up to four weeks with approval from both your manager and HR.",
        maternity_paternity=[7],
    ),
    _case(
        "split", "conditional", "medium",
        "Could I take a week when my partner gives birth and save the other week for two months later?",
        "Yes, with manager approval to split the two paid weeks into two blocks. Both must fall within three months of birth.",
        maternity_paternity=[3],
    ),
    _case(
        "international", "conditional", "medium",
        "I'm booking an overseas client visit and the usual travel partner is unavailable. What must happen before I book and what should I keep?",
        "Use the HR portal travel request form to get manager and department head approval before booking. "
        "If booking independently because the travel partner is unavailable, retain all receipts for reimbursement.",
        travel_expense=[2, 3],
    ),
    _case(
        "holiday-shift", "conditional", "medium",
        "Support needs me on a declared holiday. If I get holiday pay, do I lose the day off in exchange?",
        "No. You are entitled to a compensatory day off within 30 days in addition to any holiday pay required by local law.",
        holidays=[5],
    ),
    _case(
        "suspension", "conditional", "easy",
        "Can my manager temporarily bring us back on site for a project that needs face-to-face work?",
        "Yes. Managers can temporarily suspend home working for such projects and should give affected "
        "employees at least one week's notice where possible.",
        work_from_home=[8],
    ),
    _case(
        "retaliation", "conditional", "medium",
        "I witnessed harassment based on disability but wasn't the target. Should I report it now or wait for the person affected?",
        "Witnesses are encouraged to report it to HR immediately through the confidential reporting channel.",
        code_of_conduct=[3, 7],
    ),
    # Explicit thresholds and arithmetic from stated rates
    _case(
        "earned", "numerical", "medium",
        "I've completed seven full months of full-time service this year and used four annual leave days. "
        "Starting from zero, what should be left?",
        "At 1.5 days per completed month, seven months earn 10.5 days. Subtracting four leaves 6.5 days.",
        leave=[2],
    ),
    _case(
        "holiday-debit", "numerical", "easy",
        "My approved vacation spans five weekdays that I'd normally work. One is a declared public holiday. How many days come off my balance?",
        "Four days. The public holiday is excluded and the annual leave balance adjusts automatically.",
        holidays=[6],
    ),
    _case(
        "bills", "numerical", "hard",
        "I have a standing WFH agreement. This month's internet was 1,800 and mobile was 750, both substantially for work. "
        "How much can I claim in local currency?",
        "Up to 2,250 total. Internet is capped at 1,500 per month and the 750 mobile bill is below its separate monthly cap of 1,000.",
        reimbursement=[4],
    ),
    _case(
        "approval-boundary", "numerical", "medium",
        "Are the sign-offs different for two separate employee claims of 4,999 and exactly 5,000 in local currency?",
        "The 4,999 claim needs only direct manager approval. At 5,000 the claim requires both manager and finance department approval.",
        reimbursement=[7],
    ),
    _case(
        "early-release", "numerical", "medium",
        "The company elected payment in lieu after I served 42 days of a 60-day notice period. What do I get for the rest?",
        "Full salary and benefits for the remaining 18 days (60 minus 42) because the company initiated payment in lieu.",
        notice_period=[4],
    ),
    # Missing employee context or competing wording in a policy
    _case(
        "notice-for-leave", "ambiguous", "hard",
        "I'm planning casual leave for an errand. I saw one working day in the handbook. Is that the only timing rule?",
        "Section 4 says ideally at least one working day ahead. Section 5 requires planned casual leave "
        "through the HR portal at least three working days ahead. Three working days meets both. "
        "Same-day requests are accepted for genuine emergencies.",
        leave=[4, 5],
    ),
    _case(
        "extra-days", "ambiguous", "medium",
        "Can I save my two extra days off for next year?",
        "Do you mean floating holidays or unused annual leave? Floating holidays expire at year-end. "
        "Unused annual leave can carry forward up to 10 days in total.",
        holidays=[3], leave=[2],
    ),
    _case(
        "claim-clock", "ambiguous", "medium",
        "I got back from a trip yesterday, but I bought my home office chair a month ago. "
        "Does my deadline for filing the chair receipt run from yesterday?",
        "Was the chair a home office setup expense or a trip expense? For home office setup the "
        "30-day deadline runs from the purchase. Only trip expenses use the 15-day window from return.",
        reimbursement=[3, 6], travel_expense=[9],
    ),
    _case(
        "home-eligibility", "ambiguous", "hard",
        "I'm new here. Can I start working from my flat twice a week?",
        "Have you been confirmed, and does your job require a fixed physical presence? Normally you must "
        "complete probation, have a suitable role and agree the arrangement with your manager for up to two days a week. "
        "Applying during probation requires special manager approval.",
        probation=[7], work_from_home=[2, 3],
    ),
    _case(
        "adoption-age", "ambiguous", "medium",
        "We're adopting soon. How much paid time do I get, and does it start when the paperwork is signed?",
        "How old is the child, and is this a legal adoption? For legal adoption of a child under one year, "
        "the policy grants 12 paid weeks starting on placement. It does not specify an entitlement for older children.",
        maternity_paternity=[4],
    ),
    _case(
        "drinks", "ambiguous", "medium",
        "Can I put the wine from last night's dinner on my expense report?",
        "Was it manager-pre-approved client entertainment? Alcohol is excluded except in that context. "
        "A valid receipt is required.",
        reimbursement=[2, 8],
    ),
    _case(
        "maternity-window", "misleading", "hard",
        "I have 100 service days overall but only 75 in the year before my due date. Surely my lifetime total qualifies me for maternity leave?",
        "No. The minimum is 80 days of service in the 12 months preceding expected delivery. The 75 days in that window fall short.",
        maternity_paternity=[2],
    ),
    # Incorrect premises
    _case(
        "weekend", "misleading", "easy",
        "The public holiday falls on Sunday, so Monday is automatically off, right?",
        "No automatic shift applies. HR must explicitly announce an adjustment for that year "
        "and publish the adjusted date with the annual holiday calendar.",
        holidays=[4],
    ),
    _case(
        "receipts", "misleading", "medium",
        "I spent less on meals than the daily allowance on my approved trip. Do I have to send receipts to avoid losing the difference?",
        "No. The per diem covers meals and incidentals regardless of actual spending and requires no receipts.",
        travel_expense=[6],
    ),
    _case(
        "former-employee", "misleading", "easy",
        "Once I'm off payroll I can show a new employer our confidential unreleased product plans, right?",
        "No. Sharing confidential company information externally requires proper authorization even after employment ends.",
        code_of_conduct=[5],
    ),
    _case(
        "assets", "misleading", "medium",
        "My laptop is all I need to turn in, and I can mail it next week after my last day, correct?",
        "Return all company-issued assets, including the laptop, access cards, mobile devices and physical documents, "
        "to IT or facilities by your last working day. Unreturned assets may be deducted from final settlement.",
        exit_process=[5],
    ),
    _case(
        "rehire", "misleading", "easy",
        "I left in good standing and completed every exit step. That guarantees me my old job back, doesn't it?",
        "No. You remain eligible for rehire consideration under the standard hiring process in effect at the time.",
        exit_process=[9],
    ),
    _case(
        "remote-gathering", "misleading", "medium",
        "My contract says fully remote, so I can always skip in-person team days, can't I?",
        "Fully remote employees are expected to attend in-person team gatherings when requested with reasonable notice.",
        work_from_home=[5],
    ),
    # Policy gaps and questions that only the non-HR corpus could answer
    _case(
        "six-hours", "unanswerable", "hard",
        "I'm an analyst below director level and my flight is exactly six hours. Which class does the policy assign me?",
        "The policy does not specify a class at exactly six hours. It assigns economy below six hours "
        "and premium economy above six hours for employees below director level.",
        travel_expense=[4],
    ),
    _case(
        "surrogacy", "unanswerable", "hard",
        "I'm becoming a parent through surrogacy. How many paid weeks are specifically allocated to an intended parent?",
        "The policy mentions surrogacy in its purpose but gives no specific paid duration for an intended parent through surrogacy.",
        maternity_paternity=[1, 2, 3, 4],
    ),
    _case(
        "hotel-rate", "unanswerable", "medium",
        "What exact nightly hotel cap can I use for my upcoming trip to Mumbai?",
        "The policy gives no Mumbai amount. Finance publishes caps annually by city tier. "
        "Exceeding the applicable cap requires prior written approval.",
        travel_expense=[5],
    ),
    _case(
        "ethics-address", "unanswerable", "easy",
        "What's the exact email address for confidential ethics complaints?",
        "The code mentions a dedicated ethics mailbox but gives no address. The HR portal's ethics reporting form is another confidential option.",
        code_of_conduct=[7],
    ),
    _case(
        "personal-balance", "unanswerable", "medium",
        "How many paid sick days are left in my account today?",
        "The policy cannot show your personal balance. It sets an annual entitlement of 10 paid sick days "
        "with no carryover. During probation sick leave is prorated from joining.",
        leave=[3], probation=[7],
    ),
    _case(
        "holiday-date", "unanswerable", "easy",
        "Is the Bengaluru office closed for Diwali next year?",
        "The policy does not list the dates for Bengaluru. Check the location-specific calendar on the HR portal. "
        "The office closes on declared public holidays.",
        holidays=[2, 7, 8],
    ),
    _case(
        "department-budget", "unanswerable", "medium",
        "I'm preparing our department budget. What percentage of quarterly spending can go toward travel and entertainment?",
        "I can only help with HR policies. I don't have the departmental budget limit.",
    ),
    _case(
        "sales-quota", "unanswerable", "easy",
        "For my performance presentation, what percentage of Q3 quota did the APAC sales team achieve?",
        "I can only help with HR policies. I don't have regional sales performance figures.",
    ),
]
