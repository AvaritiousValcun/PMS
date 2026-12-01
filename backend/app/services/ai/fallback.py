"""Built-in answers used when no AI provider is configured or it fails.
Never invents data: account/projection answers only use the supplied context.
General answers come from the hand-written knowledge base below."""
import re
from decimal import Decimal
from ...constants import CURRENCY
from .classify import asks_about_others, ACTION

DISCLAIMER = ('This is a simulated projection based on stated assumptions. '
              'It is not a guaranteed pension benefit.')
GENERAL_TAG = ' (General information, not specific to your account.)'

# ---------------------------------------------------------------- etiquette
GREETING = re.compile(r"^\s*(hi|hello|hey|hallo|habari|good (morning|afternoon|evening)|greetings|howdy|sasa)\b", re.I)
THANKS = re.compile(r"\b(thanks|thank you|thankyou|asante|cheers|much appreciated|appreciate)\b", re.I)
BYE = re.compile(r"\b(bye|goodbye|see you|good night|talk later|that'?s all|i'?m done)\b", re.I)
HOW_ARE_YOU = re.compile(r"\bhow are you|how'?s it going|how do you do|are you (ok|well)\b", re.I)
WHO_ARE_YOU = re.compile(r"\b(who|what) are you|your name|are you (an? )?(ai|bot|robot|human|real|chatgpt|claude)|"
                         r"what can you (do|help)|how (do|does) (you|this) work|\bhelp\b|what do you know", re.I)
SORRY = re.compile(r"\b(sorry|my bad|apologi[sz]e|oops)\b", re.I)
RUDE = re.compile(r"\b(stupid|useless|idiot|dumb|rubbish|trash|shut up|hate you|damn|crap|sucks?)\b", re.I)
ADVICE = re.compile(r"\b(should i|which (fund|stock|investment|bank)|best (fund|investment|stock)|"
                    r"invest in|buy (stocks?|shares?|bitcoin)|crypto|forex|bet)\b", re.I)

# ------------------------------------------------------------ knowledge base
# (regex, answer). First match wins, so specific topics come before broad ones.
KB = [
    (r"employee contribution|my (share|part) of|how much (do|should) i (pay|contribute|put)",
     "Your employee contribution is the part of your salary you pay into your pension account each month. "
     "The rate is a system rule set by the administrator (Rules page), and each month gets one record with an "
     "employee part and an employer part. It joins your balance once a pension officer verifies it."),
    (r"employer contribution|what does my employer (pay|put|contribute)",
     "The employer contribution is the amount your employer pays into your account on top of your own "
     "contribution. Both parts are recorded together for each month and both count toward your balance once verified."),
    (r"contribution rate|percent(age)? of (my )?salary|how are (my )?contributions? (calculated|worked out)",
     "By default each month's contribution is your monthly salary multiplied by the employee rate and the employer "
     "rate set in the system rules. An officer can record different actual amounts if payroll differs. "
     "The Calculator page shows the rates your projection uses."),
    (r"verif|pending|reject|approv|not (showing|reflect|updated|added)|hasn'?t (appeared|reflected)|why (is|isn'?t|hasn'?t) my",
     "A new contribution starts as pending. A pension officer checks it and either verifies it, which posts it to "
     "your balance, or rejects it with a reason, after which that month can be submitted again. Pending and rejected "
     "records do not count toward your balance. Your Contributions page shows the status of each month."),
    (r"missing|late contribution|skipped|gap in|not paid|unpaid|up to date",
     "A month is 'missing' when no contribution record exists for it. Your Contributions page shows your history so "
     "you can spot gaps. If a month looks wrong, speak to your employer's HR or a pension officer, who can record it."),
    (r"ledger|transactions?|how is (my )?balance (calculated|worked out|computed)|append|tamper",
     "Your balance is never typed in by hand. It is the sum of ledger entries, and each verified contribution posts "
     "entries that are never edited or deleted. Mistakes are corrected by new entries, so there is always a full trail."),
    (r"balance|accumulated|pension pot|\bpot\b",
     "Your accumulated balance is the total of all verified contributions and approved adjustments posted to your "
     "account. To see your own figure, ask me 'what is my balance?' or open the Overview page."),
    (r"retirement age|when can i retire|early retirement|retire early|late retirement|normal retirement",
     "The normal retirement age is the age at which benefits are projected to start. It is a configurable setting in "
     "this system. Retiring earlier means fewer years of contributions and growth and more years of "
     "payments, so the monthly income is usually lower."),
    (r"lump ?sum",
     "A lump sum means taking part or all of the pension pot as a single payment instead of regular income. It gives "
     "flexibility, but the money has to last, so many schemes combine a smaller lump sum with a regular income."),
    (r"annuity|drawdown|payout|monthly (benefit|income|pension)|income in retirement",
     "Turning a pot into income can be done by drawing it down over a set number of years. This system estimates a "
     "level monthly amount over a chosen payout period using an annuity rate. It is an estimate, not an offer."),
    (r"defined contribution|defined benefit|\bdc\b|\bdb\b|type of (pension|scheme)",
     "In a defined contribution scheme, like the one modelled here, the amounts paid in are known and the final "
     "pot depends on contributions and investment growth. In a defined benefit scheme the pension is a formula, "
     "usually based on salary and years of service."),
    (r"vest(ing|ed)",
     "Vesting is the point at which employer contributions become fully yours. This system treats all "
     "verified contributions as part of your balance and does not model a vesting schedule."),
    (r"withdraw|early access|cash out|leave (my )?(job|work)|quit|resign|change (of )?employer|new employer|portab|transfer (my )?pension|exit",
     "This system records and reports contributions. It does not process withdrawals, exits or transfers, and I can't "
     "do that for you. Rules for leaving a job, early access or moving a pension depend on the scheme, so please "
     "speak to a pension officer."),
    (r"beneficiar|nominee|next of kin|death|die\b|died|survivor|inherit|spouse|widow",
     "A beneficiary is the person who receives your pension benefits if you die. Beneficiaries are not recorded in "
     "this system yet, so please ask a pension officer how to register them with your scheme."),
    (r"compound|interest|rate of return|investment return|growth|\breturn\b",
     "Investment return is the growth earned on your balance. Compounding means growth is earned on earlier growth "
     "too, which is why starting early matters so much. Returns here are assumed in projections only and are never "
     "guaranteed. Your verified balance is not credited with interest in this system."),
    (r"risk|diversif|volatil|market (crash|fall)|lose money",
     "Investments can fall as well as rise. Spreading money across different assets, known as diversification, "
     "reduces the effect of any single loss, and longer time horizons can smooth out short-term swings. Projections "
     "here use one steady assumed return, which real markets will not follow."),
    (r"\bfees?\b|charges?|costs?|admin(istration)? (fee|charge)",
     "Fees and charges reduce what your pension earns over time. The projections in this system assume no fees, so "
     "real outcomes can be lower. Ask your scheme for its charges."),
    (r"\btax\b|taxes|taxable|tax relief|paye",
     "Pensions often have tax rules for contributions, growth and payouts, and they differ by country and scheme. "
     "This system does not calculate tax, and I can't give tax advice. Please check with a tax adviser or your pension officer."),
    (r"inflation|cost of living|purchasing power",
     "Inflation reduces what money can buy over time. The projections here do not adjust for inflation, so future "
     "amounts will buy less than the same figure today. Treat results as a guide to scale, not exact purchasing power."),
    (r"calculator|how (does|do) (the )?(projection|calculation|simulation)|assumption",
     "The calculator takes your current balance, your monthly contributions, years to retirement, an assumed annual "
     "return, and payout years. It compounds monthly, assumes level month-end payments, and ignores inflation, tax "
     "and fees. You can change the assumptions on the Calculator page and save results to your history."),
    (r"projection|simulat|forecast",
     "A projection estimates your future balance from your current balance, expected contributions and an assumed "
     "return. It is an illustration, not a promise. Ask me 'what will I get when I retire?' for yours."),
    (r"statement",
     "A pension statement lists your contributions and transactions over a period, with employee and employer totals "
     "and your resulting balance. Download it as PDF or Excel from the Statements page."),
    (r"save more|extra|voluntary|increase (my )?contribution|contribute more|boost|top ?up",
     "Contributing more, or starting earlier, usually has a large effect on the final pot. You can test this on the "
     "Calculator page by raising the monthly amounts. Changing your actual contribution is arranged through your "
     "employer or a pension officer, not through this assistant."),
    (r"salary|pay rise|raise|promotion|wage",
     "Contributions are normally based on your monthly salary. If your salary changes, ask your employer or a "
     "pension officer to update your record so future contributions are calculated correctly."),
    (r"plan(ning)?\b|prepare|tips?|how (can|do) i retire|retire comfortably|financial goal",
     "Some general ideas: start early, contribute steadily, check your statement for gaps, review your projection "
     "once a year, think about inflation, and avoid relying on a single source of income. This is general education, "
     "not personal financial advice."),
    (r"wrong|mistake|error|incorrect|dispute|complain|doesn'?t (look|seem) right|discrepan",
     "If something looks wrong, first check your Statements and Contributions pages. Then contact a pension officer "
     "with the month and amount in question. Every change in this system is recorded in an audit log, so it can be traced."),
    (r"privacy|my data|who can see|confidential|secure|security|safe",
     "You can only see your own records. Pension officers manage records, auditors have read-only access, and "
     "administrators manage users and rules. Sensitive actions are written to an audit log. I only read your own "
     "figures and never move money."),
    (r"password|scam|phish|fraud|suspicious|hack",
     "Never share your password, and be cautious of anyone asking for it, even if they claim to be from the pension "
     "scheme. Use a long, unique password and change it from Menu > Change password. Staff will never need it."),
    (r"audit|transparen|who changed",
     "Every sensitive action, such as logins, verifications and rule changes, is recorded in an audit log that "
     "auditors can review. That is what lets balances be traced and trusted."),
    (r"officer|auditor|admin(istrator)?|roles?\b|who (does|can)",
     "There are four roles. Members see their own account. Pension officers register members and verify "
     "contributions. Auditors have read-only oversight. Administrators manage users and rules."),
    (r"kes|currency|shilling|ksh",
     "All amounts in this system are shown in Kenya shillings (KES)."),
    (r"\bpension\b|retirement (savings|scheme|plan)|what is a pension",
     "A pension is a retirement savings arrangement. Contributions are paid in while you work, accumulate in your "
     "account, and are later used to provide income in retirement."),
    (r"\bcontribut",
     "A contribution is a payment into your pension account. Each month has one record with an employee part and an "
     "employer part. It only counts toward your balance once a pension officer has verified it."),
]
KB = [(re.compile(p, re.I), a) for p, a in KB]

NAV_TOPICS = [
    (r"password", "Open the MENU tab on the left edge and choose Change password."),
    (r"profile|my details|update|edit|phone|address|email", "Open My Profile in the top bar to view your details and update the ones you are allowed to change."),
    (r"statement|report|download|pdf|excel|export", "Open Statements in the top bar, pick Statement or Projection, choose your dates, then use Download PDF or Download Excel."),
    (r"calculator|projection|simulat", "Open Calculator in the top bar, adjust the assumptions if you wish, and run it. Tick the save box to keep it in your history."),
    (r"contribution|history|deposit", "Open Contributions in the top bar to see every month with its status (pending, verified or rejected)."),
    (r"balance|overview|dashboard|home", "Open Overview in the top bar for your balance, recent activity and trend."),
    (r"assistant|chat|help", "You are already in Assistant. Use it for questions about your account, projections and pension terms."),
]
NAV_DEFAULT = ("Use the top bar to move between pages: Overview (balance and trend), My Profile, Contributions, "
               "Calculator, Statements (PDF and Excel) and Assistant. The MENU tab on the left edge also has "
               "Change password, text size and display options.")

EXAMPLES = ("Try: 'what is my balance?', 'when will I retire and what could I get?', 'why is my contribution "
            "pending?', 'what is vesting?', or 'where do I download my statement?'")


def money(v) -> str:
    return f'{CURRENCY} {Decimal(str(v)):,.2f}'


def _kb(question: str):
    for rx, text in KB:
        if rx.search(question):
            return text
    return None


def _navigation(question: str, role: str) -> str:
    if role != 'member':
        return 'Use the top bar to move between sections. Your role determines which sections are available.'
    hits = [t for rx, t in NAV_TOPICS if re.search(rx, question, re.I)]
    return hits[0] if hits else NAV_DEFAULT


def _account(question: str, ctx: dict) -> dict:
    acc = ctx.get('account')
    if not acc:
        return {'text': 'I can only show account details to a signed-in member for their own account, '
                        'and I could not find account data for this session.', 'answer_type': 'account'}
    q = question.lower()
    recent = ctx.get('recent_contributions') or []
    pending = ctx.get('pending_count') or 0
    verified_recent = [c for c in recent if c['status'] == 'verified']
    lines = []
    if re.search(r'employer|employee', q) and not re.search(r'what is', q):
        lines.append(f"Of your {money(acc['balance'])} balance, {money(acc['employee_total'])} came from your own "
                     f"contributions and {money(acc['employer_total'])} from your employer.")
    elif re.search(r'pending|unverified|missing|up to date|not (showing|reflect)', q):
        if pending:
            lines.append(f"You have {pending} contribution(s) awaiting verification. They are not in your balance yet; "
                         f"it currently stands at {money(acc['balance'])}.")
        else:
            lines.append(f"You have no pending contributions. Your balance stands at {money(acc['balance'])}.")
    elif re.search(r'last|latest|recent|history', q) and recent:
        lines.append('Your most recent contributions: ' + '; '.join(
            f"{c['period']} {money(c['total'])} ({c['status']})" for c in recent[:5]) + '.')
        lines.append(f"Current verified balance: {money(acc['balance'])}.")
    else:
        lines.append(f"Your current balance is {money(acc['balance'])} (employee {money(acc['employee_total'])}, "
                     f"employer {money(acc['employer_total'])}). This is actual data from your verified records.")
        if verified_recent:
            c = verified_recent[0]
            lines.append(f"Your latest verified contribution was {money(c['total'])} for {c['period']}.")
    if pending and not re.search(r'pending|unverified|missing', q):
        lines.append(f"{pending} contribution(s) are pending verification and are not yet in your balance.")
    lines.append("Ask 'what will I get when I retire?' to see a simulated projection.")
    return {'text': ' '.join(lines), 'answer_type': 'account'}


def _general(question: str) -> dict:
    q = question.strip()
    out = lambda t, tag=False: {'text': t + (GENERAL_TAG if tag else ''), 'answer_type': 'general'}
    if asks_about_others(q):
        return out("I can only talk about your own account. I can't share or discuss anyone else's balance or "
                   "details. If you need help with another person's record, they or a pension officer will need to handle it.")
    if RUDE.search(q):
        return out("I'm sorry I wasn't helpful. I'd like to put that right: tell me what you're trying to find out, "
                   "for example your balance, a projection or what a term means. " + EXAMPLES)
    if ACTION.search(q):
        return out("I can't move money, change balances or edit records. I only read your own figures. "
                   "A pension officer can help with changes, and you can raise them with your employer's HR.")
    if ADVICE.search(q):
        return out("I can't give personal investment or financial advice. I can explain terms like risk, return and "
                   "inflation, or show a simulated projection based on assumptions you choose. For advice on "
                   "specific products, please speak to a licensed adviser.")
    if GREETING.search(q) and len(q.split()) <= 6:
        return out("Hello! I'm the pension assistant. I can show your own balance and contributions, run a "
                   "simulated retirement estimate, explain pension terms and point you to the right page. " + EXAMPLES)
    if HOW_ARE_YOU.search(q):
        return out("I'm doing well, thank you for asking! How can I help with your pension today?")
    if THANKS.search(q):
        return out("You're welcome! Ask me anything else about your pension whenever you like.")
    if BYE.search(q):
        return out("Goodbye, and thank you for using the pension assistant. Take care!")
    if SORRY.search(q):
        return out("No problem at all. How can I help?")
    if WHO_ARE_YOU.search(q) and not re.search(r'pension|contribution|balance', q, re.I):
        return out("I'm the pension assistant built into this system. I'm a built-in helper that works from prepared "
                   "answers plus your own records, not a person. I can read your balance and contributions, run a "
                   "simulated projection, explain pension terms and guide you around. I never move money or see anyone "
                   "else's data. " + EXAMPLES)
    kb = _kb(q)
    if kb:
        return out(kb, True)
    return out("I don't have a built-in answer to that. I can explain pension terms such as contributions, balance, "
               "retirement age, vesting or projections, describe your own account figures, or help you find things "
               "in the system. " + EXAMPLES)


def fallback_answer(question: str, qtype: str, context: dict, role: str = 'member') -> dict:
    ctx = context or {}
    if qtype == 'account':
        return _account(question, ctx)

    if qtype == 'projection':
        p = ctx.get('projection')
        if not p:
            return {'text': 'I cannot run a projection without your account data. Open Calculator from the '
                            'top bar to run one. ' + DISCLAIMER, 'answer_type': 'projection'}
        return {'text': (f"Simulation: if you keep contributing about {money(p['monthly_total'])} a month for "
                         f"{p['years']} more years with an assumed {p['annual_return_pct']}% annual return, your "
                         f"balance could reach roughly {money(p['projected_balance'])}, giving an estimated "
                         f"{money(p['monthly_benefit'])} a month over {p['payout_years']} years. "
                         f"Assumptions: level contributions, month-end payments, no inflation, tax or fees. "
                         f"You can change these assumptions on the Calculator page. " + DISCLAIMER),
                'answer_type': 'projection'}

    if qtype == 'navigation':
        return {'text': _navigation(question, role), 'answer_type': 'navigation'}

    return _general(question)
