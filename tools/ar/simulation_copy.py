"""Keep the in-app simulation narration independent of field workflows."""
import json
from pathlib import Path


def bilingual(en, ar):
    return {"en": en, "ar": ar}


def caption(title, text):
    return {"title": bilingual(*title), "text": bilingual(*text)}


VIRTUAL_CAPTIONS = {
    "start": caption(
        ("Preparing the scene", "جارٍ تجهيز المشهد"),
        ("The bundled photograph and 3D reconstruction are loading.",
         "جارٍ تحميل الصورة وإعادة البناء ثلاثية الأبعاد المرفقتين."),
    ),
    "find": caption(
        ("Virtual viewpoint", "زاوية رؤية افتراضية"),
        ("The preview selects a viewpoint on the bundled photograph.",
         "تختار المعاينة زاوية رؤية على الصورة المرفقة."),
    ),
    "mark": caption(
        ("Aligning virtual guides", "محاذاة الأدلة الافتراضية"),
        ("The preview steps through reference points on the photograph.",
         "تتنقل المعاينة بين النقاط المرجعية على الصورة."),
    ),
    "spot": caption(
        ("Next virtual step", "الخطوة الافتراضية التالية"),
        ("This photograph shows one viewpoint. Continue to the reconstruction.",
         "تعرض هذه الصورة زاوية واحدة. تابع إلى إعادة البناء."),
    ),
    "check": caption(
        ("Compare the alignment", "مقارنة المحاذاة"),
        ("The standing parts fade in and out over the photograph for comparison.",
         "تظهر الأجزاء القائمة وتختفي تدريجيًا فوق الصورة للمقارنة."),
    ),
}


def for_simulation(item):
    captions = item["site"]["captions"]
    for key in captions.keys() & VIRTUAL_CAPTIONS.keys():
        captions[key] = VIRTUAL_CAPTIONS[key]
    note = item["note"]
    if "AI-assisted" in note["en"]:
        item["note"] = bilingual(
            "This is an illustrative reconstruction. The colours are AI-assisted interpretations and their historical placement is unknown.",
            "هذه إعادة بناء توضيحية. الألوان تفسيرات بمساعدة الذكاء الاصطناعي ولا يُعرف موضعها التاريخي.",
        )
    else:
        item["note"] = bilingual(
            "This is an illustrative reconstruction on a bundled photograph. Use the controls to compare the views.",
            "هذه إعادة بناء توضيحية على صورة مرفقة. استخدم أدوات التحكم لمقارنة المشاهد.",
        )
    return item


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[2] / "assets/ar_demo/sites.json"
    items = json.loads(path.read_text(encoding="utf8"))
    path.write_text(
        json.dumps([for_simulation(item) for item in items], ensure_ascii=False, indent=1) + "\n",
        encoding="utf8",
        newline="\n",
    )
