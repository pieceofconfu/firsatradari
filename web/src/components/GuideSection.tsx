import { CheckCircle2, ExternalLink, Lightbulb, ShieldAlert } from 'lucide-react';
import { TURKEY_APPLICATION_GUIDE } from '../data/guideContent';

export function GuideSection() {
  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-200/90 bg-white p-6 dark:border-slate-800 dark:bg-[#131F30]">
        <h2 className="text-xl font-extrabold text-[#102033] dark:text-white sm:text-2xl">
          Türkiye’den Yurt Dışına Ücretsiz Başvuru Rehberi
        </h2>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-600 dark:text-slate-300">
          Erasmus+, Avrupa Dayanışma Programı (ESC) ve resmi devlet burslarına başvurmak için aracı
          kurumlara tek kuruş ödemen gerekmez. Aşağıdaki 5 adımlı yol haritası, Türkiye’den başvuran
          lise, üniversite ve yeni mezun gençlerin en sık sorduğu soruları sade Türkçeyle yanıtlar.
        </p>

        <div className="mt-4 flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 text-sm text-emerald-950 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200">
          <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-medteal-700 dark:text-emerald-400" />
          <p>
            <strong>Sıfır Aracı Ücreti İlkesi:</strong> Resmi AB (ESC/Erasmus+) ve kamu bursları
            ücretsizdir. Danışmanlık veya ön kayıt ücreti isteyen ticari hesaplara itibar etme.
          </p>
        </div>
      </div>

      <div className="space-y-4">
        {TURKEY_APPLICATION_GUIDE.map((item) => (
          <article
            key={item.id}
            className="rounded-2xl border border-slate-200/90 bg-white p-5 dark:border-slate-800 dark:bg-[#131F30] sm:p-6"
          >
            <h3 className="text-lg font-bold text-[#102033] dark:text-white">{item.title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
              {item.summary}
            </p>

            <ul className="mt-4 space-y-2.5">
              {item.bullets.map((bullet) => (
                <li
                  key={bullet}
                  className="flex items-start gap-2.5 text-sm leading-relaxed text-slate-700 dark:text-slate-200"
                >
                  <CheckCircle2
                    className="mt-0.5 h-4 w-4 shrink-0 text-medteal-700 dark:text-emerald-400"
                    aria-hidden="true"
                  />
                  <span>{bullet}</span>
                </li>
              ))}
            </ul>

            <div className="mt-4 flex items-start gap-2.5 rounded-xl bg-[#F7F8FA] p-3.5 text-xs leading-relaxed text-slate-700 dark:bg-[#0B1320] dark:text-slate-300">
              <Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" />
              <span>
                <strong>İpucu:</strong> {item.tip}
              </span>
            </div>

            {item.officialLinks && item.officialLinks.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {item.officialLinks.map((link) => (
                  <a
                    key={link.url}
                    href={link.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-[#102033] hover:border-crimson-600 hover:text-crimson-600 dark:border-slate-700 dark:bg-[#0F1929] dark:text-slate-100 dark:hover:border-rose-400 dark:hover:text-rose-300"
                  >
                    <span>{link.label}</span>
                    <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                  </a>
                ))}
              </div>
            )}
          </article>
        ))}
      </div>
    </div>
  );
}
