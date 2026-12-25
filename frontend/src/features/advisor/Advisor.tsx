import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { ConversationExpired, type AdvisorMessaging } from '../../lib/advisorGateway';
import { AcademicAnswer } from './AcademicAnswer';
import { parseAcademicPresentation, type AcademicPresentation } from './academicPresentation';
import { ApprovedSources } from './ApprovedSources';
import { parseApprovedSourceBundle, type ApprovedSourceBundle } from './sourceBundle';
import styles from './Advisor.module.css';

const copy = {
  en: { title: 'Ask RegisterGuard', intro: 'Academic planning guidance, separate from your eligibility check.', unavailable: 'Live advisor is not available yet.', reason: 'The advisor connection is pending. You can still explore the reviewed catalog and check eligibility in the planner.', help: 'Find your next step', links: [['How do I find course requirements?', '/workspace/tree'], ['How do I check eligibility?', '/workspace/planner'], ['What does needs review mean?', '/about']], message: 'Your question', placeholder: 'Live messaging is unavailable', send: 'Send', notice: 'Advisory guidance only. The university remains the final authority.', retry: 'Try again', clear: 'Clear conversation', confirm: 'Clear this conversation?', cancel: 'Cancel', error: 'The advisor could not respond. Please try again.', pending: 'Waiting for the advisor…', clarification: 'More information needed', tooLong: 'Please enter a question of up to 2000 characters.', user: 'You', assistant: 'RegisterGuard' },
  ar: { title: 'اسأل RegisterGuard', intro: 'إرشاد للتخطيط الأكاديمي منفصل عن فحص الأهلية.', unavailable: 'المساعد المباشر غير متاح بعد.', reason: 'ربط المساعد قيد الانتظار. يمكنك استكشاف فهرس المقررات المراجع وفحص الأهلية من المخطط.', help: 'اعرف خطوتك التالية', links: [['كيف أجد متطلبات المقررات؟', '/workspace/tree'], ['كيف أفحص الأهلية؟', '/workspace/planner'], ['ماذا تعني تحتاج مراجعة؟', '/about']], message: 'سؤالك', placeholder: 'المحادثة المباشرة غير متاحة', send: 'إرسال', notice: 'إرشاد استشاري فقط. الجامعة هي المرجع النهائي.', retry: 'حاول مجددًا', clear: 'مسح المحادثة', confirm: 'هل تريد مسح هذه المحادثة؟', cancel: 'إلغاء', error: 'تعذر الحصول على رد من المساعد. حاول مجددًا.', pending: 'بانتظار رد المساعد…', clarification: 'معلومات إضافية مطلوبة', tooLong: 'أدخل سؤالًا لا يتجاوز 2000 حرف.', user: 'أنت', assistant: 'RegisterGuard' },
};

const messagingCopy = {
  en: {
    loading: 'Checking Advisor availability…', unavailable: 'Live advisor is not available yet.',
    disabled: 'Live messaging is disabled.', missing_configuration: 'The Advisor service is missing configuration.',
    access_required: 'Advisor messaging requires authorized access.', available: 'Messaging is available.',
    reviewPending: 'Academic content and citations are awaiting review. You can ask about planning, eligibility, or the reviewed catalog.',
    unsupported: 'Request not supported', planning: 'How do I plan my courses?', context: 'Selected course',
  },
  ar: {
    loading: 'جارٍ التحقق من توفر المساعد…', unavailable: 'المساعد المباشر غير متاح بعد.',
    disabled: 'المحادثة المباشرة غير مفعّلة.', missing_configuration: 'إعدادات خدمة المساعد غير مكتملة.',
    access_required: 'المحادثة تتطلب وصولاً مصرحاً به.', available: 'المحادثة متاحة.',
    reviewPending: 'المحتوى الأكاديمي والاستشهادات قيد المراجعة. يمكنك السؤال عن التخطيط أو الأهلية أو الفهرس المراجع.',
    unsupported: 'الطلب غير مدعوم', planning: 'كيف أخطط لمقرراتي؟', context: 'المقرر المحدد',
  },
};

export type AdvisorReply = {
  kind: 'answer' | 'clarification' | 'review' | 'unsupported';
  text: string;
  approved_sources?: ApprovedSourceBundle;
  academic?: AcademicPresentation;
};
export interface AdvisorGateway {
  send: (message: string, signal: AbortSignal, onEvent?: (event: import('../../lib/advisorGateway').AdvisorProgress) => void) => Promise<unknown>;
  reset: () => Promise<void>;
}
function safeReply(value: unknown, selectedCourseId?: string): AdvisorReply {
  if (!value || typeof value !== 'object') throw new Error('Invalid response');
  const reply = value as Record<string, unknown>;
  const allowedKeys = ['kind', 'text', 'approved_sources', 'academic'];
  if (Object.keys(reply).some(key => !allowedKeys.includes(key))) throw new Error('Invalid response');
  if (reply.kind !== 'answer' && reply.kind !== 'clarification' && reply.kind !== 'review' && reply.kind !== 'unsupported') throw new Error('Invalid response');
  if (typeof reply.text !== 'string' || !reply.text.trim() || reply.text.length > 16000) throw new Error('Invalid response');
  const hasSourceField = Object.prototype.hasOwnProperty.call(reply, 'approved_sources');
  const hasSources = hasSourceField && reply.approved_sources !== null;
  const approvedSources = hasSources ? parseApprovedSourceBundle(reply.approved_sources) : null;
  const academic = reply.academic === undefined ? null : parseAcademicPresentation(reply.academic, approvedSources?.citations.length ?? 0);
  if (reply.academic !== undefined && (!academic || reply.kind !== 'answer'
      || (approvedSources && academic.course_id !== approvedSources.course_id))) throw new Error('Invalid academic answer');
  // Keep answers and their citations atomic so invalid sources cannot be silently dropped.
  if (hasSources && (reply.kind !== 'answer' || !approvedSources
    || (!academic && selectedCourseId !== undefined
      && (!/^\d{7}$/.test(selectedCourseId) || approvedSources.course_id !== selectedCourseId)))) {
    throw new Error('Invalid response');
  }
  return {
    kind: reply.kind,
    text: reply.text,
    ...(approvedSources ? { approved_sources: approvedSources } : {}),
    ...(academic ? { academic } : {}),
  };
}
type Turn = { question: string; reply: AdvisorReply };

function ReplyText({ text }: { text: string }) {
  // Render only the supported Markdown subset as React text, never HTML or links.
  const lines = text.split('\n');
  return <div dir="auto">{lines.map((line, index) => {
    const bullet = line.startsWith('- ');
    const content = (bullet ? line.slice(2) : line).split(/(\*\*[^*\n]+\*\*|\b[0-9]{7}\b)/g).map((part, i) => {
      if (/^[0-9]{7}$/.test(part)) return <bdi dir="ltr" key={i}>{part}</bdi>;
      if (part.startsWith('**') && part.endsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>;
      return part;
    });
    return <p key={index} dir="auto">{bullet ? '• ' : null}{content}</p>;
  })}</div>;
}

export function Advisor({ gateway, selectedCourseId, messaging = gateway ? 'available' : 'unavailable', reviewPending = false, contextControls }: {
  gateway?: AdvisorGateway | undefined; selectedCourseId?: string | undefined; messaging?: AdvisorMessaging; reviewPending?: boolean;
  contextControls?: ReactNode;
} = {}) {
  const { locale } = useAppState();
  const t = copy[locale];
  const status = messagingCopy[locale];
  const [draft, setDraft] = useState('');
  const [turns, setTurns] = useState<Turn[]>([]);
  const [busy, setBusy] = useState(false);
  const [preview, setPreview] = useState<string[]>([]);
  const [providerActive, setProviderActive] = useState(false);
  const [error, setError] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [previousGateway, setPreviousGateway] = useState(gateway);
  const request = useRef<AbortController | null>(null);
  const composer = useRef<HTMLTextAreaElement>(null);
  const pending = useRef(false);
  const restoreFocus = useRef(false);
  useEffect(() => { if (!busy && !confirm && restoreFocus.current) { restoreFocus.current = false; composer.current?.focus(); } }, [busy, confirm]);
  if (gateway !== previousGateway) {
    setPreviousGateway(gateway);
    setDraft(''); setTurns([]); setBusy(false); setError(false); setConfirm(false); setPreview([]); setProviderActive(false);
  }
  useLayoutEffect(() => () => {
    request.current?.abort(); request.current = null; pending.current = false;
  }, [gateway]);
  async function send() {
    const question = draft.trim();
    if (!gateway || !question || question.length > 2000 || pending.current || confirm) return;
    pending.current = true;
    const controller = new AbortController();
    request.current = controller;
    setBusy(true); setError(false);
    try {
      const reply = safeReply(await gateway.send(question, controller.signal, event => {
        if (request.current !== controller || controller.signal.aborted) return;
        if (event.event === 'content') setPreview(lines => [...lines, event.value]);
        else if (event.value === 'provider') setProviderActive(true);
      }), selectedCourseId);
      if (request.current !== controller || controller.signal.aborted) return;
      setTurns(old => [...old, { question, reply }]); setDraft('');
    } catch (failure) {
      if (request.current === controller && !controller.signal.aborted) {
        if (failure instanceof ConversationExpired) setTurns([]);
        setError(true);
      }
    } finally {
      if (request.current === controller) {
        request.current = null; pending.current = false; restoreFocus.current = true;
        setBusy(false); setPreview([]); setProviderActive(false);
      }
    }
  }
  async function clear() {
    if (!gateway || pending.current) return;
    const controller = new AbortController();
    request.current = controller;
    pending.current = true; setBusy(true); setConfirm(false); setError(false);
    try {
      await gateway.reset();
      if (request.current === controller) { setTurns([]); setDraft(''); }
    } catch {
      if (request.current === controller) setError(true);
    } finally {
      if (request.current === controller) {
        request.current = null; pending.current = false; restoreFocus.current = true; setBusy(false);
      }
    }
  }
  return <div className={styles.page} lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
    <header><h1>{t.title}</h1><p>{t.intro}</p></header>
    <section className={styles.panel} aria-label={t.title}>
      <div className={styles.unavailable} role="status"><span className={styles.serviceIcon} aria-hidden="true">ⓘ</span>
        <h2>{status[messaging]}</h2>{reviewPending && gateway && <p>{status.reviewPending}</p>}
      </div>
      {contextControls ?? (selectedCourseId && <p>{status.context} <bdi dir="ltr">{selectedCourseId}</bdi></p>)}
      {gateway && turns.length === 0 && <Button type="button" variant="secondary" disabled={busy || confirm}
        onClick={() => { setDraft(status.planning); composer.current?.focus(); }}>{status.planning}</Button>}
      {turns.length === 0 && <div className={styles.help}><h2>{t.help}</h2><ul>{t.links.map(([label, path]) => <li key={path}><Link to={path}><span>{label}</span><span className={styles.linkArrow} aria-hidden="true">{locale === 'ar' ? '←' : '→'}</span></Link></li>)}</ul></div>}
      {turns.length > 0 && <div className={styles.transcript} aria-live="polite">{turns.map((turn, i) => <div key={i} className={styles.turn}><div className={styles.question}><strong>{t.user}</strong><p dir="auto">{turn.question}</p></div><div className={styles.answer}><strong>{t.assistant}</strong>{(turn.reply.kind === 'clarification' || turn.reply.kind === 'unsupported') && <p className={styles.kind}>{turn.reply.kind === 'clarification' ? t.clarification : status.unsupported}</p>}<ReplyText text={turn.reply.text}/>{turn.reply.academic && <AcademicAnswer value={turn.reply.academic}/>}
        {turn.reply.approved_sources && <ApprovedSources value={turn.reply.approved_sources} locale={locale}/>}</div></div>)}</div>}
      {busy && <p role="status">{providerActive ? (locale === 'ar' ? 'جارٍ التحقق من الإجابة…' : 'Checking the answer…') : t.pending}</p>}
      {preview.length > 0 && <div className={styles.answer} aria-live="polite">
        <ReplyText text={preview.join('\n')}/>
      </div>}
      {error && <p role="alert">{t.error}</p>}
      <form className={styles.form} onSubmit={event => { event.preventDefault(); void send(); }}>
        <label htmlFor="advisor-question">{t.message}</label><textarea ref={composer} id="advisor-question" dir="auto" value={draft} onChange={event => setDraft(event.target.value)} maxLength={2000} disabled={!gateway || busy || confirm} placeholder={!gateway ? t.placeholder : undefined} rows={3}/>
        <div className={styles.actions}><Button type="submit" disabled={!gateway || busy || confirm || !draft.trim()}>{t.send}</Button>
          {busy && draft && <Button type="button" variant="quiet" onClick={() => request.current?.abort()}>{locale === 'ar' ? 'إيقاف الرد' : 'Stop response'}</Button>}
          {gateway && (turns.length > 0 || draft.length > 0) && <Button type="button" variant="quiet" disabled={busy || confirm} onClick={() => setConfirm(true)}>{t.clear}</Button>}</div>
      </form>
      {confirm && <div className={styles.confirm} role="group" aria-label={t.confirm}><p>{t.confirm}</p><div className={styles.actions}><Button variant="secondary" onClick={() => { restoreFocus.current = true; setConfirm(false); }}>{t.cancel}</Button><Button onClick={() => void clear()}>{t.clear}</Button></div></div>}
    </section><p className={styles.notice}>{t.notice}</p>
  </div>;
}
