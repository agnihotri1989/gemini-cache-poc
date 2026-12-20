def get_hr_handbook() -> str:
    """Static document (~2,500+ tokens) jo har request mein repeat hoga."""
    header = (
        "ACME INDIA TECH PVT LTD - EMPLOYEE HR HANDBOOK (2026)\n"
        "Office Location: Noida Sector 62 & Bengaluru HSR Layout.\n"
        "Core Rules: Casual Leave = 12 days/year, Sick Leave = 10 days/year, "
        "Diwali Bonus = 1 month basic salary for employees completing 6+ months, "
        "WFH Policy = Hybrid (Tuesday & Thursday mandatory in-office), "
        "Health Insurance = ₹5 Lakhs family floater covered 100% by company.\n\n"
    )
    # Realistic policy clauses repeat karke token count ~2,500+ le ja rahe hain
    clauses = "\n".join(
        f"Clause {i:03d}: For Grade-{i % 5 + 1} employees in Department-{i % 4 + 1}, "
        "travel reimbursement requests must be submitted on the Keka portal within 7 working days "
        "with valid GST invoices and manager approval. Meal allowance is capped at ₹800 per day "
        "for domestic client visits across India."
        for i in range(1, 75)
    )
    return header + clauses

from src.gemini_cache_poc.handbook import get_hr_handbook