from pathlib import Path  # جيب أداة Path الجاهزة للتعامل مع الملفات والفولدرات

RUNBOOK_DIR = Path("runbooks")  # إعداد ثابت: الفولدر اللي فيهو الـ runbooks


def load_runbooks(folder: Path) -> dict[str, str]:  # ماكينة: بتاخد فولدر، بترجّع قاموس
    """Read every .md file in the folder. Returns {file name: text}."""
    runbooks = {}  # قاموس فاضي
    for path in sorted(folder.glob("*.md")):  # لف على كل ملف .md بالترتيب الأبجدي
        runbooks[path.name] = path.read_text(encoding="utf-8")  # احفظ: اسم الملف ← نصو
    return runbooks  # سلّم القاموس المليان للي نادى الدالة


def main() -> None:  # المدير: الخطوات الرئيسية بالترتيب
    runbooks = load_runbooks(RUNBOOK_DIR)  # 1. جيب الملفات واستلم القاموس
    print(f"Found {len(runbooks)} runbooks")  # 2. اطبع عددهم
    for name, text in runbooks.items():  # 3. لف على كل (اسم، نص)
        words = len(text.split())  # عدّ الكلمات
        title = text.splitlines()[0] if text else "(empty)"  # أول سطر، أو (empty) لو فاضي
        print(f"- {name}: {words} words | {title}")  # اطبع سطر للملف


if __name__ == "__main__":  # لو الملف اتشغّل مباشرة (ما اتستورد)
    main()  # شغّل المدير