/* FE-AM-02 disposable design preview. No network calls or student records. */
const params = new URLSearchParams(location.search);
const screen = ['overview', 'about', 'components'].includes(params.get('screen')) ? params.get('screen') : 'overview';
const language = params.get('lang') === 'ar' ? 'ar' : 'en';
const capture = params.get('capture') === '1';
const wireframe = params.get('mode') === 'wireframe';
const alternate = params.get('layout') === 'alternate';
const state = ['empty', 'stale', 'error'].includes(params.get('state')) ? params.get('state') : 'selected';

const copy = {
  en: {
    skip:'Skip to content',brandSub:'Course planning',workspace:'WORKSPACE',planningAid:'Academic planning aid',languageButton:'العربية',more:'More',
    navOverview:'Overview',navTree:'Course tree',navCourses:'My courses',navEligibility:'Eligibility',navHelp:'Ask RegisterGuard',navAbout:'About & limitations',navOverviewShort:'Overview',navTreeShort:'Tree',navCoursesShort:'Courses',navEligibilityShort:'Check',
    overviewEyebrow:'YOUR PLANNING DESK',overviewTitle:'Planning workspace',overviewIntro:'See the course path before choosing what to check.',exploreTree:'Explore course tree',demoExplanation:'Synthetic course names, selections and prerequisite links for design review.',
    pathEyebrow:'COURSE PATH',pathTitle:'Understand what comes first',viewAsList:'View as list',viewAsPath:'View as path',pathIntro:'A small DEMO path shows how prerequisite connections will be read.',courseOne:'Foundations of AI',courseTwo:'Programming methods',courseThree:'Machine learning',selectedCompleted:'Selected as completed',prerequisiteStep:'Prerequisite step',selectedDesired:'Selected as desired',requiresOne:'requires the previous DEMO course',requiresTwo:'requires the previous DEMO course',treeFoot:'The complete interactive tree belongs to the curriculum view.',openTree:'Open the full tree',
    selectionEyebrow:'CURRENT SELECTIONS',selectionTitle:'Your courses',editCourses:'Edit courses',completed:'Completed',declared:'Declared by you',desired:'Desired',toCheck:'To check later',noCheck:'No eligibility check has run in this DEMO session.',prepareCheck:'Prepare a check',advisory:'Advisory only. RegisterGuard does not verify seats, timetable fit, or official registration.',readLimits:'Read limitations',emptySelection:'No courses selected yet. Explore the tree to begin.',staleCheck:'Previous check — selections changed. Check again before relying on it.',errorCheck:'Course paths are unavailable. Your DEMO selections remain visible.',
    aboutEyebrow:'SCOPE & TRUST',aboutTitle:'About & limitations',aboutLede:'A planning aid for a limited pilot catalog. Understand the boundary before relying on a result.',advisoryLabel:'Advisory only',advisoryDescription:'RegisterGuard does not verify seats, timetable fit, or official registration.',coverageTitle:'What this pilot covers',coverageBody:'RegisterGuard explores a limited, reviewed AI-specialization pilot catalog. The catalog and design examples are not verified university policy. Course names and links in this visual study are synthetic DEMO data.',meaningTitle:'What a result means',meaningBody:'A status describes only the available reviewed rules and supplied information.',eligible:'Eligible for review',eligibleBody:'May proceed to review under available rules; no registration decision.',ineligible:'Not eligible',ineligibleBody:'A displayed prerequisite or condition is unmet.',alreadyCompleted:'Already completed',completedBody:'The supplied record marks this course completed.',needsReview:'Needs review',reviewBody:'A rule or fact is incomplete, unknown, or ambiguous.',limitsTitle:'What is not checked',limitSeats:'Course seats or section availability',limitTime:'Timetable fit or schedule conflicts',limitOfficial:'Official enrollment decisions',limitRecords:'Real student records in this DEMO',methodTitle:'How decisions are made',methodBody:'Only the deterministic Core sets course status. The Agent and retrieval features may coordinate or explain, but cannot change that status. Missing prerequisite coverage never proves that a course has no prerequisites.',returnWorkspace:'Return to workspace',onThisPage:'ON THIS PAGE',
    components:'Components',systemEyebrow:'SHARED FOUNDATION',componentsTitle:'Components & tokens',componentsIntro:'A visual contract for all four frontend owners. DEMO content only.',palette:'Palette',typography:'Typography',typeSample:'See the path clearly.',typeBody:'Course planning should make the next step easy to understand.',actions:'Actions',primary:'Primary action',secondary:'Secondary',quiet:'Quiet action',danger:'Remove',focused:'Focus state',disabled:'Unavailable',buttonNote:'48px primary height · 44px minimum touch target · visible focus ring.',statuses:'Core status display',statusNote:'Labels are display-only. No browser-side eligibility logic.',inputs:'Inputs & course rows',searchLabel:'Search courses',searchPlaceholder:'Name or seven-digit ID',states:'States & notices',noCheckShort:'No check yet',openDialog:'Preview dialog',componentFooter:'Shared shell, buttons, fields, notices and status display: Ammar · Tree/detail: Abdullah · Planner/results: Mohammad · Landing/tutorial/advisor: Khaled.',scopeTitle:'Screen handoff',scopeBody:'This navigation destination belongs to another screen owner. This visual study shows Ammar’s shared shell, overview, about page and components.',close:'Close',dialogTitle:'Review before clearing',dialogBody:'A consequential action needs a clear title, explanation and a way to cancel.',cancel:'Cancel',clearSelection:'Clear selection'
  },
  ar: {
    skip:'تجاوز إلى المحتوى',brandSub:'تخطيط المقررات',workspace:'مساحة العمل',planningAid:'مساعد لتخطيط المقررات',languageButton:'English',more:'المزيد',
    navOverview:'نظرة عامة',navTree:'شجرة المقررات',navCourses:'مقرراتي',navEligibility:'التحقق من الأهلية',navHelp:'اسأل RegisterGuard',navAbout:'حول الأداة وحدودها',navOverviewShort:'نظرة عامة',navTreeShort:'الشجرة',navCoursesShort:'مقرراتي',navEligibilityShort:'تحقق',
    overviewEyebrow:'مساحة تخطيطك',overviewTitle:'مساحة التخطيط',overviewIntro:'تعرّف إلى مسار المقررات قبل اختيار ما تريد التحقق منه.',exploreTree:'استكشف شجرة المقررات',demoExplanation:'أسماء المقررات والاختيارات وروابط المتطلبات هنا اصطناعية لأغراض مراجعة التصميم.',
    pathEyebrow:'مسار المقررات',pathTitle:'اعرف ما يسبق المقرر',viewAsList:'عرض كقائمة',viewAsPath:'عرض كمسار',pathIntro:'يوضح مسار تجريبي صغير طريقة قراءة روابط المتطلبات السابقة.',courseOne:'أساسيات الذكاء الاصطناعي',courseTwo:'أساليب البرمجة',courseThree:'تعلّم الآلة',selectedCompleted:'محدد كمكتمل',prerequisiteStep:'خطوة متطلب سابق',selectedDesired:'محدد كمرغوب',requiresOne:'يتطلب المقرر التجريبي السابق',requiresTwo:'يتطلب المقرر التجريبي السابق',treeFoot:'الشجرة التفاعلية الكاملة ضمن عرض المقررات.',openTree:'افتح الشجرة الكاملة',
    selectionEyebrow:'اختياراتك الحالية',selectionTitle:'مقرراتك',editCourses:'تعديل المقررات',completed:'مكتملة',declared:'حسب إدخالك',desired:'مرغوبة',toCheck:'للتحقق لاحقًا',noCheck:'لم يُجرَ فحص أهلية في هذه الجلسة التجريبية.',prepareCheck:'التحضير للفحص',advisory:'للإرشاد فقط. لا يتحقق RegisterGuard من المقاعد أو توافق الجدول أو التسجيل الرسمي.',readLimits:'اقرأ الحدود',emptySelection:'لم تختر مقررات بعد. استكشف الشجرة للبدء.',staleCheck:'الفحص السابق قديم لأن الاختيارات تغيرت. أعد الفحص قبل الاعتماد عليه.',errorCheck:'مسارات المقررات غير متاحة. اختياراتك التجريبية ما زالت ظاهرة.',
    aboutEyebrow:'النطاق والثقة',aboutTitle:'حول الأداة وحدودها',aboutLede:'أداة مساعدة للتخطيط ضمن فهرس تجريبي محدود. تعرّف إلى حدودها قبل الاعتماد على النتائج.',advisoryLabel:'للإرشاد فقط',advisoryDescription:'لا يتحقق RegisterGuard من المقاعد أو توافق الجدول أو التسجيل الرسمي.',coverageTitle:'ما الذي يغطيه هذا النموذج؟',coverageBody:'يساعد RegisterGuard في استكشاف فهرس تجريبي محدود جرت مراجعته لمقررات تخصص الذكاء الاصطناعي. الفهرس وأمثلة التصميم ليست سياسة جامعية مؤكدة. أسماء المقررات وروابطها في هذا العرض بيانات اصطناعية تجريبية.',meaningTitle:'ماذا تعني النتيجة؟',meaningBody:'تصف الحالة القواعد المتاحة التي جرت مراجعتها والمعلومات المقدمة فقط.',eligible:'مؤهل للمراجعة',eligibleBody:'يمكن متابعة المراجعة وفق القواعد المتاحة؛ ولا يعني ذلك قرار تسجيل.',ineligible:'غير مؤهل',ineligibleBody:'يوجد متطلب سابق أو شرط غير مستوفى ظاهر في النتيجة.',alreadyCompleted:'مكتمل سابقًا',completedBody:'تشير البيانات المقدمة إلى إكمال هذا المقرر.',needsReview:'يتطلب مراجعة',reviewBody:'توجد قاعدة أو معلومة ناقصة أو مجهولة أو ملتبسة.',limitsTitle:'ما الذي لا نتحقق منه؟',limitSeats:'توفر المقاعد أو الشعب',limitTime:'توافق الجدول أو تعارض المواعيد',limitOfficial:'قرارات التسجيل الرسمية',limitRecords:'سجلات طلاب حقيقية في هذا العرض التجريبي',methodTitle:'كيف تتحدد الحالات؟',methodBody:'تحدد النواة الحتمية وحدها حالة المقرر. يمكن للوكيل واسترجاع المعلومات التنسيق أو الشرح، لكنهما لا يغيران الحالة. غياب بيانات المتطلبات السابقة لا يثبت عدم وجود متطلبات.',returnWorkspace:'العودة إلى مساحة التخطيط',onThisPage:'في هذه الصفحة',
    components:'المكونات',systemEyebrow:'الأساس المشترك',componentsTitle:'المكونات والألوان',componentsIntro:'مرجع بصري مشترك لأعضاء فريق الواجهة الأربعة. المحتوى تجريبي فقط.',palette:'الألوان',typography:'الخطوط',typeSample:'افهم المسار بوضوح.',typeBody:'يساعدك تخطيط المقررات على فهم الخطوة التالية.',actions:'الإجراءات',primary:'إجراء أساسي',secondary:'ثانوي',quiet:'هادئ',danger:'إزالة',focused:'حالة التركيز',disabled:'غير متاح',buttonNote:'ارتفاع الزر الأساسي 48 بكسل · هدف لمس 44 بكسل على الأقل · إطار تركيز واضح.',statuses:'عرض حالات النواة',statusNote:'هذه التسميات للعرض فقط. لا تتخذ الواجهة قرار الأهلية.',inputs:'الحقول وصفوف المقررات',searchLabel:'ابحث عن مقرر',searchPlaceholder:'اسم أو رمز من سبعة أرقام',states:'الحالات والتنبيهات',noCheckShort:'لا يوجد فحص بعد',openDialog:'معاينة نافذة',componentFooter:'الهيكل والأزرار والحقول والتنبيهات والحالات: عمار · الشجرة والتفاصيل: عبدالله · التخطيط والنتائج: محمد · الرئيسية والشرح والمساعد: خالد.',scopeTitle:'تسليم تصميم الشاشة',scopeBody:'هذه الوجهة من مسؤولية عضو آخر في الفريق. يعرض هذا النموذج الهيكل المشترك وصفحة التخطيط وصفحة الحدود والمكونات الخاصة بعمار.',close:'إغلاق',dialogTitle:'راجع قبل المسح',dialogBody:'الإجراء المؤثر يحتاج عنوانًا واضحًا وشرحًا وخيارًا للإلغاء.',cancel:'إلغاء',clearSelection:'مسح الاختيارات'
  }
};

document.documentElement.lang = language;
document.documentElement.dir = language === 'ar' ? 'rtl' : 'ltr';
document.body.classList.toggle('capture', capture);
document.body.classList.toggle('wireframe', wireframe);
document.body.classList.toggle('layout-alternate', alternate);
document.querySelectorAll('[data-i18n]').forEach(element => {
  const value = copy[language][element.dataset.i18n];
  if (value) element.textContent = value;
});
document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
  const value = copy[language][element.dataset.i18nPlaceholder];
  if (value) element.setAttribute('placeholder', value);
});
document.querySelectorAll('.page').forEach(page => page.hidden = page.id !== `${screen}-page`);
document.querySelectorAll('[data-nav], [data-screen-link]').forEach(item => {
  if ((item.dataset.nav || item.dataset.screenLink) === screen) item.setAttribute('aria-current', 'page');
  else item.removeAttribute('aria-current');
});
document.title = `${copy[language][screen === 'overview' ? 'overviewTitle' : screen === 'about' ? 'aboutTitle' : 'componentsTitle']} · RegisterGuard FE-AM-02`;

function linkFor(nextScreen) {
  const url = new URL(location.href);
  url.searchParams.set('screen', nextScreen);
  url.searchParams.set('lang', language);
  url.searchParams.delete('capture');
  return `${url.pathname}${url.search}`;
}
document.querySelectorAll('[data-screen-link]').forEach(link => link.href = linkFor(link.dataset.screenLink));
function goWith(key, value) {
  const url = new URL(location.href);
  if (value === null) url.searchParams.delete(key);
  else url.searchParams.set(key, value);
  url.searchParams.delete('capture');
  location.href = `${url.pathname}${url.search}`;
}
document.querySelectorAll('[data-preview-screen]').forEach(button => {
  button.setAttribute('aria-pressed', String(button.dataset.previewScreen === screen));
  button.addEventListener('click', () => goWith('screen', button.dataset.previewScreen));
});
document.querySelector('[data-preview-layout]').setAttribute('aria-pressed', String(alternate));
document.querySelector('[data-preview-layout]').addEventListener('click', () => goWith('layout', alternate ? null : 'alternate'));
document.querySelector('[data-preview-mode]').setAttribute('aria-pressed', String(wireframe));
document.querySelector('[data-preview-mode]').addEventListener('click', () => goWith('mode', wireframe ? null : 'wireframe'));
document.querySelector('[data-preview-lang]').addEventListener('click', () => goWith('lang', language === 'ar' ? 'en' : 'ar'));
document.querySelector('#language-button').addEventListener('click', () => goWith('lang', language === 'ar' ? 'en' : 'ar'));

const more = document.querySelector('#mobile-more');
const moreButton = document.querySelector('#more-button');
if (screen === 'about') moreButton.setAttribute('aria-current', 'page');
moreButton.addEventListener('click', () => {
  more.hidden = !more.hidden;
  moreButton.setAttribute('aria-expanded', String(!more.hidden));
});
document.addEventListener('click', event => {
  if (!more.hidden && !more.contains(event.target) && !moreButton.contains(event.target)) {
    more.hidden = true;
    moreButton.setAttribute('aria-expanded', 'false');
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !more.hidden) {
    more.hidden = true;
    moreButton.setAttribute('aria-expanded', 'false');
    moreButton.focus();
  }
});

document.querySelectorAll('[data-scroll]').forEach(button => button.addEventListener('click', () => {
  document.getElementById(button.dataset.scroll).scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
}));
const pathButton = document.querySelector('#path-view-button');
const pathList = document.querySelector('#path-list');
pathButton.addEventListener('click', () => {
  pathList.hidden = !pathList.hidden;
  pathButton.setAttribute('aria-expanded', String(!pathList.hidden));
  pathButton.querySelector('span').textContent = copy[language][pathList.hidden ? 'viewAsList' : 'viewAsPath'];
});

if (state !== 'selected') {
  const check = document.querySelector('#check-state span');
  check.textContent = copy[language][state === 'empty' ? 'emptySelection' : state === 'stale' ? 'staleCheck' : 'errorCheck'];
  if (state === 'empty') {
    document.querySelectorAll('.selection-panel .course-row').forEach(row => row.hidden = true);
    document.querySelector('.selection-panel .check-state .link-button').hidden = true;
  }
  if (state === 'error') {
    document.querySelector('.path-panel').classList.add('path-error');
    document.querySelector('.path-visual').hidden = true;
    document.querySelector('.path-panel .section-note').textContent = copy[language].errorCheck;
  }
}

let dialogOpener = null;
function openDialog(dialog) {
  dialogOpener = document.activeElement;
  dialog.showModal();
  dialog.querySelector('[data-close-dialog]').focus();
}
document.querySelectorAll('[data-scope]').forEach(button => button.addEventListener('click', () => openDialog(document.querySelector('#scope-dialog'))));
document.querySelector('#open-dialog').addEventListener('click', () => openDialog(document.querySelector('#sample-dialog')));
document.querySelectorAll('[data-close-dialog]').forEach(button => button.addEventListener('click', () => button.closest('dialog').close()));
document.querySelectorAll('dialog').forEach(dialog => dialog.addEventListener('close', () => dialogOpener?.focus()));
if (params.get('overlay') === 'dialog') openDialog(document.querySelector('#sample-dialog'));
if (params.get('overlay') === 'more') moreButton.click();
