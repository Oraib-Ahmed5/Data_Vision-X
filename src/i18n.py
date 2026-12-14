"""
Bilingual (English / Arabic) translation dictionary for DATA VISION X.
"""

from __future__ import annotations

TRANSLATIONS = {
    "en": {
        "nav_title": "Navigation",
        "lang_label": "Language / اللغة",
        "upload_csv": "Upload Your CSV",
        "active_ds": "Active Dataset",
        "shape": "Shape",
        "rows": "rows",
        "cols": "cols",
        "pages": [
            "1. Overview",
            "2. Dataset Lab",
            "3. Visualization Playground",
            "4. Live Simulation",
            "5. Pandas Data Wrangling",
            "6. Analytics Insights",
            "7. Code Explorer",
            "8. Export Center",
            "9. About Project",
        ],
        "hero_overview_title": "DATA VISION X — AI Analytics Control Center",
        "kpi_records": "Total Records",
        "kpi_features": "Total Features",
        "kpi_num": "Numerical",
        "kpi_cat": "Categorical",
        "kpi_missing": "Missing Values",
        "kpi_quality": "Quality Score",
    },
    "ar": {
        "nav_title": "التنقل الرئيسي",
        "lang_label": "Language / اللغة",
        "upload_csv": "ارفع ملف CSV الخاص بك",
        "active_ds": "البيانات النشطة",
        "shape": "الأبعاد",
        "rows": "صف",
        "cols": "عمود",
        "pages": [
            "1. نظرة عامة",
            "2. مختبر البيانات",
            "3. ساحة التصور البياني",
            "4. المحاكاة المباشرة",
            "5. معالجة البيانات (Pandas)",
            "6. الرؤى التحليلية",
            "7. مستكشف الأكواد",
            "8. مركز التصدير",
            "9. حول المشروع",
        ],
        "hero_overview_title": "DATA VISION X — مركز التحكم بالتحليلات الذكية",
        "kpi_records": "إجمالي السجلات",
        "kpi_features": "إجمالي الأعمدة",
        "kpi_num": "الأعمدة الرقمية",
        "kpi_cat": "الأعمدة الفئوية",
        "kpi_missing": "القيم المفقودة",
        "kpi_quality": "جودة البيانات",
    },
}


def t(lang: str, key: str):
    """Return translated string/list for the given language."""
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)
