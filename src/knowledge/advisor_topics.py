"""Project-authored study guidance grounded in reviewed Catalog titles.

The topic labels and explanations are general educational orientation. None
are institutional syllabus claims, registration advice, or PDF-derived text.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from .academic_request import academic_text


# These general study explanations have their own public reference. They are
# independent of course evidence and cannot establish syllabus coverage.
CONCEPTS = (
    (r"\binverted (?:index(?:es)?|indices)\b|الفهرس المعكوس|الفهارس المعكوسة|الفهرس المقلوب|الفهرسة المعكوسة",
     "An inverted index maps a term to the documents containing it. Suppose 'search' occurs in A and B, and 'engine' occurs in B and C. To answer 'search AND engine', intersect the two lists and return B. This avoids scanning every document for each query.",
     "يربط الفهرس المعكوس الكلمات بمعرّفات الوثائق. إذا وردت «بحث» في A وB، و«محرك» في B وC، فإن استعلام البحث عن الكلمتين معاً يعيد B بعد أخذ تقاطع القائمتين. هكذا يمكن البحث دون فحص كل وثيقة من جديد.",
     "Introduction to Information Retrieval, §1.3 (nlp.stanford.edu/IR-book/html/htmledition/processing-boolean-queries-1.html)"),
    (r"\bforward index(?:es)?\b|الفهرس الامامي|الفهرس المباشر",
     "A forward index stores terms by document. Document A could have the terms 'search' and 'engine'; the inverted index reorganizes these associations by term for retrieval.",
     "يربط الفهرس الأمامي كل وثيقة بالمصطلحات التي تتضمنها. مثلاً، تحتوي الوثيقة A على «بحث» و«محرك»؛ ويعيد الفهرس المعكوس ترتيب هذه الروابط حسب المصطلح لتسهيل البحث.",
     "Introduction to Information Retrieval, §1.2 (nlp.stanford.edu/IR-book/html/htmledition/a-first-take-at-building-an-inverted-index-1.html)"),
    (r"\bgradient descent\b|الانحدار التدرجي|النزول التدرجي|انحدار التدرج",
     "Gradient descent adjusts model parameters step by step using the negative gradient of the loss. The learning rate controls the size of each update.",
     "يحدّث الانحدار التدرجي معاملات النموذج خطوةً بعد خطوة باتجاه سالب تدرج دالة الخسارة، ويحدد معدل التعلم مقدار كل تحديث.",
     "Google Machine Learning Crash Course, Gradient descent (developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent)"),
    (r"\blogistic regression\b|الانحدار اللوجستي",
     "Binary logistic regression maps a linear score through the sigmoid function to estimate an outcome probability. A chosen threshold can turn that probability into a class prediction.",
     "يحوّل الانحدار اللوجستي الثنائي الدرجة الخطية إلى احتمال للنتيجة باستخدام الدالة السينية، ويمكن اختيار عتبة لتحويل الاحتمال إلى تصنيف.",
     "Google Machine Learning Crash Course, Logistic regression (developers.google.com/machine-learning/crash-course/logistic-regression)"),
    (r"\bsupervised learning\b|التعلم الخاضع للاشراف|التعلم الموجه",
     "Supervised learning fits a model to examples with known target values. For instance, labelled email examples can train a classifier to identify likely spam in new messages.",
     "يدرّب التعلم الخاضع للإشراف نموذجاً على أمثلة ذات نتائج معروفة. مثلاً يمكن استخدام رسائل مصنفة لتدريب نموذج يتعرف على الرسائل المزعجة الجديدة.",
     "Google Introduction to ML, Supervised learning (developers.google.com/machine-learning/intro-to-ml/supervised)"),
    (r"\bunsupervised learning\b|التعلم غير الخاضع للاشراف|التعلم غير الموجه",
     "Unsupervised learning searches for structure in examples without target labels. Clustering, for instance, groups similar observations according to chosen features and a similarity measure.",
     "يبحث التعلم غير الخاضع للإشراف عن بنية البيانات دون تسميات مستهدفة. ومن أمثلته التجميع، الذي يضم المشاهدات المتشابهة وفق ميزات ومقياس تشابه محددين.",
     "Google Introduction to ML (developers.google.com/machine-learning/intro-to-ml/what-is-ml)"),
    (r"\bneural networks?\b|الشبكات العصبية|شبكة عصبية",
     "A neural network combines layers of weighted computations and activation functions. Training adjusts its parameters to reduce prediction loss, with backpropagation computing gradients through the layers.",
     "تتكون الشبكة العصبية من طبقات تجمع حسابات موزونة ودوال تنشيط. يحدّث التدريب معاملات النموذج لتقليل خطأ التنبؤ، ويحسب الانتشار العكسي التدرجات عبر الطبقات.",
     "Google Machine Learning Crash Course, Neural networks (developers.google.com/machine-learning/crash-course/neural-networks)"),
    (r"\b(?:cia triad|confidentiality|integrity and availability)\b|السرية والسلامة والتوافر|السرية والتكامل والتوافر",
     "Confidentiality restricts disclosure to authorized parties; integrity protects information against improper changes; availability keeps authorized access possible when needed.",
     "تعني السرية حصر الاطلاع على المعلومات بالمصرح لهم، وتعني سلامة المعلومات حمايتها من التغيير غير السليم، ويعني التوافر إمكان الوصول المصرح به عند الحاجة.",
     "NIST CSRC Glossary, Security (csrc.nist.gov/glossary/term/security)"),
    (r"\bcanny(?: edge detector| edge detection)?\b|كاني|كانى",
     "Canny finds likely image boundaries by measuring intensity gradients, thinning responses and retaining connected edges using two thresholds.",
     "تكتشف طريقة Canny الحواف المحتملة بحساب تغير شدة الإضاءة، وترقيق الاستجابات، والاحتفاظ بالحواف المتصلة باستخدام عتبتين.",
     "OpenCV Canny tutorial (docs.opencv.org/3.4.15/da/d5c/tutorial_canny_detector.html)"),
    (r"\blinked lists?\b|القوائم المترابطة|القوائم المرتبطة",
     "A singly linked list stores elements in nodes, each holding a reference to the next node. Traversal starts at the head, and insertion can reconnect neighboring nodes without shifting a contiguous array.",
     "تخزن القائمة المترابطة أحادية الاتجاه العناصر في عقد، وتحمل كل عقدة مرجعاً للعقدة التالية. يبدأ المرور من الرأس، ويمكن الإدراج بتغيير الروابط دون إزاحة عناصر مصفوفة متجاورة.",
     "OpenDSA, Linked Lists (opendsa-server.cs.vt.edu/ODSA/Books/pubbook/odsa-all-0013bb43-a12f-4ab3-9b86-73b317f1e37e/fall-2020/F20_Public/html/ListLinked.html)"),
)


def concept_background(question: str, arabic: bool) -> str:
    text = academic_text(question)
    if not re.search(r"\b(?:explain|define|difference|what is|what are|how does|how do|how works)\b|اشرح|وضح|شو يعني|ما معنى|ما هو|ما هي|الفرق|كيف (?:بشتغل|بيشتغل|يعمل|تعمل|بتشتغل)", text):
        return ""
    if re.search(r"\b(?:learning outcomes?|course objectives?|course topics?|skills will)\b|مخرجات التعلم|اهداف المقرر|مواضيع المقرر|المهارات",text):
        return ""
    matched = [(ar if arabic else en, source) for pattern, en, ar, source in CONCEPTS if re.search(pattern, text)]
    if not matched:
        return ""
    heading = ("شرح تعليمي عام للمفاهيم المعروفة من مراجع مستقلة عن وصف المقرر."
               if arabic else "General educational background from independent references; syllabus coverage is a separate question.")
    return "\n".join([heading, *(f"{definition} [{source}]" for definition, source in matched)])


def concept_patterns(question: str):
    return [pattern for pattern, *_ in CONCEPTS if re.search(pattern, academic_text(question))]


def concept_pattern(question: str):
    patterns = concept_patterns(question)
    return re.compile("|".join(f"(?:{pattern})" for pattern in patterns)) if patterns else None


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
     ("artificial_intelligence", "programming", "algorithms", "mathematics", "learning", "vision", "language")),
    (r"\bdata scientist\b|data science career|عالم بيانات|تحليل البيانات|محلل بيانات",
     ("data", "mathematics", "learning")),
    (r"machine learning engineer|deep learning|neural networks?|مهندس تعلم (?:الي|عميق)|التعلم العميق|الشبكات العصبية",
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
    r"|\b(?:courses?|topics?)\b.{0,45}\bprepare\b|اصير|اشتغل|شغل|مجال|تخصص بال|بتقوي|بتساعدني|بتفيدني|بتجهزني|تهيئ"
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
