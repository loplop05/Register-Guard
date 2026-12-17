"""Project-authored study guidance grounded in reviewed Catalog titles.

The topic labels and explanations are general educational orientation. None
are institutional syllabus claims, registration advice, or PDF-derived text.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from .academic_request import academic_text


@dataclass(frozen=True)
class StudyTopic:
    en: str
    ar: str
    titles: str
    explanation_en: str
    explanation_ar: str


TOPICS = {
    "mathematics": StudyTopic(
        "Mathematical foundations", "الأسس الرياضية", r"algebra|calculus|discrete|numerical|جبر|تفاضل|متقطعة|عددي",
        "Linear algebra represents data and model parameters as vectors and matrices. Calculus describes how quantities change.",
        "يمثل الجبر الخطي البيانات ومعاملات النماذج بمتجهات ومصفوفات، ويصف التفاضل كيفية تغير الكميات.",
    ),
    "programming": StudyTopic(
        "Programming and software", "البرمجة وتطوير البرمجيات", r"programming|software|\boop\b|برمج",
        "Programming turns a problem into steps a computer can execute. Software design helps organize those steps as a program grows.",
        "تحوّل البرمجة المشكلة إلى خطوات ينفذها الحاسوب، ويساعد تصميم البرمجيات على تنظيم هذه الخطوات مع نمو البرنامج.",
    ),
    "algorithms": StudyTopic(
        "Algorithms and data structures", "الخوارزميات وتراكيب البيانات", r"algorithms?|data structures|خوارزميات|تراكيب البيانات",
        "Data structures organize information. Algorithms specify how to work with it, and the structure can affect the efficiency of those operations.",
        "تنظّم تراكيب البيانات المعلومات، وتحدد الخوارزميات خطوات التعامل معها، وقد يؤثر اختيار التركيب في كفاءة العمليات.",
    ),
    "learning": StudyTopic(
        "Machine learning", "التعلم الآلي", r"machine learning|deep learning|neural networks|تعلم الالي|تعلم العميق|عصبية",
        "Machine learning fits models to data. Deep learning uses neural networks with multiple processing layers.",
        "يبني التعلم الآلي نماذج من البيانات، ويستخدم التعلم العميق شبكات عصبية تتضمن طبقات معالجة متعددة.",
    ),
    "language": StudyTopic(
        "Language and search", "اللغة والبحث", r"natural language|information retrieval|\bnlp\b|اللغة الطبيعية|استرجاع المعلومات",
        "Natural language processing works with text and speech. Information retrieval helps find relevant items in a collection.",
        "تعالج تقنيات اللغة الطبيعية النص والكلام، ويساعد استرجاع المعلومات على إيجاد العناصر ذات الصلة في مجموعة من الوثائق.",
    ),
    "vision": StudyTopic(
        "Images and computer vision", "الصور والرؤية الحاسوبية", r"computer vision|image processing|الرؤية الحاسوبية|رؤية الحاسوب|معالجة الصور",
        "Image processing transforms images. Computer vision uses images to extract information, such as identifying objects.",
        "تُحوّل معالجة الصور الصورَ أو تحسّنها، وتستخدم الرؤية الحاسوبية الصور لاستخراج المعلومات، مثل التعرّف على الأجسام.",
    ),
    "data": StudyTopic(
        "Data and statistics", "البيانات والإحصاء", r"data science|data mining|data analys|data analytic|big data|database|statistics|probability|احصاء|احتمالات|قواعد البيانات|علم البيانات|تنقيب البيانات|تحليل البيانات",
        "Data management organizes records for use. Statistics helps describe uncertainty and evaluate findings from data.",
        "تنظّم إدارة البيانات السجلات للاستفادة منها، ويساعد الإحصاء على وصف عدم اليقين وتقييم النتائج المستخلصة من البيانات.",
    ),
    "artificial_intelligence": StudyTopic(
        "Artificial intelligence foundations", "أسس الذكاء الاصطناعي",
        r"artificial intelligence|الذكاء الاصطناعي|robotics|روبوت",
        "AI includes methods for representing problems, searching for solutions, and learning from data.",
        "يشمل الذكاء الاصطناعي أساليب تمثيل المشكلات والبحث عن حلول والتعلم من البيانات.",
    ),
    "systems": StudyTopic(
        "Computing systems", "أنظمة الحوسبة",
        r"information technology|internet of things|location.based|computer skills|تكنولوجيا المعلومات|انترنت الاشياء|مهارات الحاسوب",
        "Computing systems combine hardware, software, and data. Connected systems also depend on communication between devices.",
        "تجمع أنظمة الحوسبة بين الأجهزة والبرمجيات والبيانات، وتعتمد الأنظمة المتصلة أيضاً على تبادل المعلومات بين الأجهزة.",
    ),
    "decision_models": StudyTopic(
        "Decision models", "نماذج اتخاذ القرار",
        r"operations research|game theory|بحوث العمليات|نظرية الالعاب",
        "Optimization models represent choices, constraints, and objectives. Game theory also considers how other decision makers affect outcomes.",
        "تمثل نماذج التحسين الخيارات والقيود والأهداف، وتبحث نظرية الألعاب أيضاً في أثر قرارات الأطراف الأخرى على النتائج.",
    ),
    "ethics": StudyTopic(
        "Professional ethics", "الأخلاقيات المهنية",
        r"professional ethics|social responsibility|اخلاقيات المهنة|المسؤولية المجتمعية",
        "Professional ethics examines responsibilities, affected parties, and trade-offs in decisions.",
        "تبحث الأخلاقيات المهنية في المسؤوليات والأطراف المتأثرة والموازنة بين الاعتبارات عند اتخاذ القرارات.",
    ),
    "security": StudyTopic(
        "Data security", "أمن البيانات",
        r"data security|امن البيانات",
        "Data security includes protecting confidentiality and integrity and keeping information available to authorized users.",
        "يشمل أمن البيانات حماية سريتها وسلامتها وإتاحتها للمستخدمين المصرح لهم.",
    ),
    "communication": StudyTopic(
        "Communication", "التواصل",
        r"communication skills|language fundamentals|مهارات الاتصال|مهارات التواصل|اللغة الالمانية",
        "Clear communication starts with the audience and purpose, then chooses language and examples that fit.",
        "يبدأ التواصل الواضح بفهم الجمهور والهدف، ثم اختيار اللغة والأمثلة التي تناسبهما.",
    ),
    "projects": StudyTopic(
        "Applied projects", "المشاريع التطبيقية",
        r"project development|graduation project|field training|مشروع التخرج|التدريب الميداني",
        "Project work benefits from defining a clear problem, testing a solution, and documenting decisions and results.",
        "يستفيد العمل على المشاريع من تحديد المشكلة بوضوح واختبار الحل وتوثيق القرارات والنتائج.",
    ),
}

# Each path is a study suggestion, not a hiring requirement or an approved degree track.
_PATHS = (
    (r"\bai engineer\b|artificial intelligence engineer|مهندس (?:ال)?ذكاء اصطناعي|تخصص بالذكاء الاصطناعي",
     ("programming", "mathematics", "learning")),
    (r"\bdata scientist\b|data science career|عالم بيانات|تحليل البيانات|محلل بيانات",
     ("data", "mathematics", "learning")),
    (r"machine learning engineer|deep learning|مهندس تعلم (?:الي|عميق)|التعلم العميق",
     ("learning", "mathematics", "data")),
    (r"software engineer|هندسة البرمجيات|مهندس برمجيات",
     ("programming", "algorithms", "systems")),
    (r"\bnlp\b|natural language processing|اللغة الطبيعية",
     ("language", "learning", "programming")),
    (r"computer vision|رؤية الحاسوب|الرؤية الحاسوبية|معالجة الصور",
     ("vision", "mathematics", "learning")),
    (r"programming|برمج", ("programming", "algorithms")),
)
_DISCOVERY = re.compile(
    r"\b(?:career|becom(?:e|ing)|useful for|skill development|courses? (?:for|to learn|will help))\b"
    r"|اصير|اشتغل|مجال|تخصص بال|بتقوي|بتساعدني|بتفيدني"
)


def study_path(question: str) -> tuple[str, ...]:
    text = academic_text(question)
    text = re.sub(r"(?<=[\u0600-\u06ff])(?=[a-z])", " ", text)
    if not _DISCOVERY.search(text):
        return ()
    return next((topics for pattern, topics in _PATHS if re.search(pattern, text)), ())


def title_topics(course: dict) -> tuple[str, ...]:
    title = academic_text(f"{course.get('name_en', '')} {course.get('name_ar', '')}")
    return tuple(key for key, topic in TOPICS.items() if re.search(topic.titles, title))
