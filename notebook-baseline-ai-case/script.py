# Seed two baseline Jupyter notebooks + sample datasets for IM cases
import os, json, random, string, math, datetime as dt
import pandas as pd
import numpy as np

# Create directories
os.makedirs("/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/policies", exist_ok=True)
os.makedirs("/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case", exist_ok=True)

# ---------- Sample dataset for IM-1: Chatbot Triage + RAG ----------
tickets = [
    ("Bagaimana cara mengajukan cuti akademik?", "layanan_cuti"),
    ("Syarat perpanjangan studi apa saja?", "aturan_studi"),
    ("Saya lupa password SIAKAD, harus bagaimana?", "akun_sso"),
    ("Kapan batas pembayaran UKT semester ini?", "keuangan"),
    ("Bagaimana alur pindah kelas?", "registrasi"),
    ("Apakah bisa cetak kartu ujian dari rumah?", "ujian"),
    ("Dokumen apa yang diperlukan untuk yudisium?", "yudisium"),
    ("Bagaimana pengajuan KRS yang telat?", "registrasi"),
    ("Di mana melihat jadwal wisuda?", "wisuda"),
    ("Apakah ada dispensasi pembayaran UKT?", "keuangan"),
    ("Bagaimana cara aktivasi email kampus?", "akun_sso"),
    ("Prosedur cuti akademik untuk mahasiswa S2 bagaimana?", "layanan_cuti"),
]

df_tickets = pd.DataFrame(tickets, columns=["text","label"])
df_tickets.to_csv("/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/faq_tickets_sample.csv", index=False)

# Simple policies corpus
policies = [
    {
        "doc_id": "POL-001",
        "title": "Cuti Akademik",
        "content": "Cuti akademik dapat diajukan maksimal 2 semester non-berurutan. Ajukan via portal akademik sebelum minggu ke-4 perkuliahan dengan melampirkan alasan dan persetujuan wali."
    },
    {
        "doc_id": "POL-002",
        "title": "Perpanjangan Studi",
        "content": "Perpanjangan studi diajukan pada semester akhir masa studi. Syarat: IPK >= 2.75 dan rekomendasi dosen pembimbing. Keputusan oleh Wakil Dekan Akademik."
    },
    {
        "doc_id": "POL-003",
        "title": "Akun SSO & Email Kampus",
        "content": "Lupa password SSO silakan reset melalui halaman sso/reset dengan NIM dan OTP ke email terdaftar. Aktivasi email kampus mengikuti panduan ICT dengan KTP dan KTM."
    },
    {
        "doc_id": "POL-004",
        "title": "Registrasi, KRS, & Pindah Kelas",
        "content": "Perubahan KRS dan pindah kelas dapat dilakukan pada masa add-drop. Mohon persetujuan dosen pengampu via sistem. Keterlambatan KRS memerlukan surat permohonan."
    },
    {
        "doc_id": "POL-005",
        "title": "Keuangan UKT",
        "content": "Batas pembayaran UKT ditetapkan pada kalender akademik. Dispensasi dapat diajukan dengan bukti kondisi finansial dan disetujui oleh bagian keuangan."
    },
    {
        "doc_id": "POL-006",
        "title": "Ujian & Kartu Ujian",
        "content": "Kartu ujian dapat dicetak dari portal mahasiswa jika syarat administrasi terpenuhi. Pastikan tidak ada tunggakan dan KRS sudah disetujui."
    },
    {
        "doc_id": "POL-007",
        "title": "Yudisium & Wisuda",
        "content": "Yudisium mensyaratkan bebas administrasi dan unggah tugas akhir. Jadwal wisuda diumumkan pada situs akademik bagian pengumuman."
    }
]
df_policies = pd.DataFrame(policies)
df_policies.to_csv("/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/policies_corpus.csv", index=False)

# ---------- Sample dataset for IM-2: E-signature event log ----------
np.random.seed(42)
n_cases = 300
start_date = dt.datetime(2025, 3, 1)
activities = ["Submit", "Verify_Admin", "Review_Pejabat", "Sign", "Notify"]
admins = ["Admin_A","Admin_B","Admin_C"]
pejabats = ["Pejabat_X","Pejabat_Y"]

rows = []
for cid in range(1, n_cases+1):
    t = start_date + dt.timedelta(days=np.random.randint(0, 60), hours=np.random.randint(8, 17))
    # Submit
    dur = np.random.exponential(0.2) # hours
    rows.append([cid, "Submit", "Pemohon", t, t+dt.timedelta(hours=dur), "complete"])
    t = t + dt.timedelta(hours=dur + np.random.exponential(1.0))  # wait to admin
    # Verify_Admin
    admin = np.random.choice(admins)
    dur = np.random.exponential(1.0)
    rows.append([cid, "Verify_Admin", admin, t, t+dt.timedelta(hours=dur), "complete"])
    t = t + dt.timedelta(hours=dur + np.random.exponential(3.0))  # queue to pejabat
    # Review_Pejabat
    pej = np.random.choice(pejabats)
    dur = np.random.exponential(2.5)
    rows.append([cid, "Review_Pejabat", pej, t, t+dt.timedelta(hours=dur), "complete"])
    t = t + dt.timedelta(hours=dur + np.random.exponential(5.0))  # delay before sign
    # Sign
    dur = np.random.exponential(0.5)
    rows.append([cid, "Sign", pej, t, t+dt.timedelta(hours=dur), "complete"])
    t = t + dt.timedelta(hours=dur + np.random.exponential(0.5))
    # Notify
    dur = np.random.exponential(0.1)
    rows.append([cid, "Notify", "Sistem", t, t+dt.timedelta(hours=dur), "complete"])

df_esign = pd.DataFrame(rows, columns=["case_id","activity","resource","start_time","end_time","status"])
df_esign.to_csv("/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/esign_event_log_sample.csv", index=False)

# ---------- Build Notebook 1: Chatbot Triage + RAG ----------
import nbformat as nbf

nb1 = nbf.v4.new_notebook()
cells1 = []

cells1.append(nbf.v4.new_markdown_cell("# IM-1: Chatbot Triage Layanan Akademik + RAG (Baseline)\n\n"
"Notebook ini men-**seed** baseline untuk: (1) klasifikasi intent tiket, (2) retrieval dokumen kebijakan (RAG sederhana). "
"Ganti dataset contoh dengan data kampusmu."))

cells1.append(nbf.v4.new_markdown_cell("## 1. Setup & Data\nFile contoh:\n- `data/faq_tickets_sample.csv` (kolom: `text`, `label`)\n- `data/policies_corpus.csv` (kolom: `doc_id`, `title`, `content`)"))

cells1.append(nbf.v4.new_code_cell("""
import pandas as pd, numpy as np
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt

tickets_path = Path('/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/faq_tickets_sample.csv')
policies_path = Path('/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/policies_corpus.csv')

df = pd.read_csv(tickets_path)
pol = pd.read_csv(policies_path)

print(df.head(), "\\n\\n", pol[['doc_id','title']].head())
print(f"Tickets: {len(df)}, Policies: {len(pol)}")
"""))

cells1.append(nbf.v4.new_markdown_cell("## 2. Baseline Intent Classification\n"
"Mulai dari pipeline klasik: **TF-IDF + Logistic Regression**. Gunakan **temporal split** jika ada stempel waktu."))

cells1.append(nbf.v4.new_code_cell("""
# Try to import scikit-learn; if unavailable, raise an informative error
try:
    from sklearn.model_selection import train_test_split
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.metrics import classification_report, confusion_matrix
except Exception as e:
    raise RuntimeError("Scikit-learn diperlukan. Jika tidak tersedia, gunakan lingkungan dengan scikit-learn.") from e

X_train, X_test, y_train, y_test = train_test_split(df['text'], df['label'], test_size=0.3, random_state=42, stratify=df['label'])

pipe = Pipeline([
    ('tfidf', TfidfVectorizer(ngram_range=(1,2), min_df=1)),
    ('clf', LogisticRegression(max_iter=200))
])

pipe.fit(X_train, y_train)
y_pred = pipe.predict(X_test)
print(classification_report(y_test, y_pred))
print("Confusion matrix:\\n", confusion_matrix(y_test, y_pred))
"""))

cells1.append(nbf.v4.new_markdown_cell("### Catatan evaluasi\n"
"- Untuk data nyata, gunakan **macro F1** (kelas seimbang) atau **weighted F1** (kelas tidak seimbang).\n"
"- Track **First Contact Resolution (FCR%)** dan **SLA** dari log produksi (post-deploy)."))

cells1.append(nbf.v4.new_markdown_cell("## 3. RAG Sederhana (TF-IDF Retrieval)\n"
"Kita pakai vektorizer yang sama untuk **retrieval** dari korpus kebijakan, lalu gabungkan top-k snippet ke jawaban template."))

cells1.append(nbf.v4.new_code_cell("""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

# Fit retriever di corpus kebijakan
vect = TfidfVectorizer(ngram_range=(1,2), min_df=1).fit(pol['content'])
doc_vecs = vect.transform(pol['content'])

def retrieve(query, k=3):
    qv = vect.transform([query])
    sims = linear_kernel(qv, doc_vecs).ravel()
    topk = sims.argsort()[::-1][:k]
    return pol.iloc[topk][['doc_id','title','content']].assign(score=sims[topk])

def answer(query):
    hits = retrieve(query, k=2)
    bullets = []
    for _, row in hits.iterrows():
        bullets.append(f"- **{row['title']}** ({row['doc_id']}): {row['content'][:240]}...")
    return "Berikut rujukan kebijakan yang relevan:\\n" + "\\n".join(bullets)

test_q = "Saya lupa password SSO, langkahnya bagaimana?"
print(answer(test_q))
"""))

cells1.append(nbf.v4.new_markdown_cell("### Guardrails\n"
"- Jika skor retrieval rendah, balas dengan **klarifikasi** + tautkan artikel terkait.\n"
"- Catat **sumber** (doc_id/title) agar jawaban **ter-audit**."))

cells1.append(nbf.v4.new_markdown_cell("## 4. Inference API (Sketsa)\n"
"Contoh fungsi yang bisa dikemas sebagai layanan sederhana."))

cells1.append(nbf.v4.new_code_cell("""
def triage_and_answer(user_text, clf=pipe, label_threshold=0.0):
    # Intent
    intent = clf.predict([user_text])[0]
    # Retrieval
    hits = retrieve(user_text, k=2)
    srcs = hits[['doc_id','title']].to_dict('records')
    response = answer(user_text)
    return {'intent': intent, 'response': response, 'sources': srcs}

triage_and_answer("Bagaimana cara mengajukan cuti akademik?")
"""))

cells1.append(nbf.v4.new_markdown_cell("## 5. Checklist Deploy\n"
"- Logging: pertanyaan, intent, confidences, doc_id yang dikutip, SLA.\n"
"- Evaluasi: sampel audit mingguan, FCR%, median SLA, CSAT.\n"
"- Privasi: redaksi PII sebelum logging."))

nb1.cells = cells1
nb1_path = "/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/IM1_Chatbot_Triage_RAG_Baseline.ipynb"
with open(nb1_path, "w", encoding="utf-8") as f:
    nbf.write(nb1, f)

# ---------- Build Notebook 2: Optimisasi Alur E-Signature ----------
nb2 = nbf.v4.new_notebook()
cells2 = []

cells2.append(nbf.v4.new_markdown_cell("# IM-2: Optimisasi Alur E-Signature & Persetujuan (Baseline)\n\n"
"Notebook ini memuat baseline **process analytics** (cycle time, bottleneck) dan simulasi **kebijakan penjadwalan** (FIFO vs deadline vs prioritas)."))

cells2.append(nbf.v4.new_markdown_cell("## 1. Load Data & Feature Engineering\nDataset contoh: `data/esign_event_log_sample.csv` (kolom: `case_id, activity, resource, start_time, end_time, status`)."))

cells2.append(nbf.v4.new_code_cell("""
import pandas as pd, numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

path = Path('/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/esign_event_log_sample.csv')
log = pd.read_csv(path, parse_dates=['start_time','end_time'])
log.head()
"""))

cells2.append(nbf.v4.new_code_cell("""
# Cycle time per case
ct = (log.groupby('case_id')
        .agg(start=('start_time','min'), end=('end_time','max'))
        .assign(cycle_hours=lambda d: (d['end']-d['start']).dt.total_seconds()/3600.0)
     )
print(ct.describe())

# Activity durations
dur = (log.assign(dur_h=lambda d:(d['end_time']-d['start_time']).dt.total_seconds()/3600.0)
          .groupby('activity')['dur_h'].describe())
dur
"""))

cells2.append(nbf.v4.new_markdown_cell("## 2. Bottleneck & Work-In-Process (WIP)\nEstimasi WIP kasar per hari dari overlap instance."))

cells2.append(nbf.v4.new_code_cell("""
# WIP estimation by day (rough): number of running cases per day
daily = []
for day, g in log.groupby(log['start_time'].dt.date):
    active_cases = g['case_id'].nunique()
    daily.append((pd.to_datetime(day), active_cases))
wip = pd.DataFrame(daily, columns=['date','active_cases']).sort_values('date')

plt.figure(figsize=(8,4))
plt.plot(wip['date'], wip['active_cases'])
plt.title('Active Cases (rough WIP) by Day')
plt.xlabel('Date'); plt.ylabel('Active Cases')
plt.tight_layout()
plt.show()
"""))

cells2.append(nbf.v4.new_markdown_cell("## 3. Simulasi Kebijakan Penjadwalan Sederhana\nKita fokus ke tahap **Review_Pejabat** & **Sign** sebagai bottleneck."))

cells2.append(nbf.v4.new_code_cell("""
# Extract queues to 'Review_Pejabat' and 'Sign' arrival times per case
stages = log.pivot_table(index='case_id', columns='activity', values='start_time', aggfunc='min')
stages = stages[['Verify_Admin','Review_Pejabat','Sign','Notify']].dropna()
stages.head()
"""))

cells2.append(nbf.v4.new_code_cell("""
# Generate synthetic 'deadline' (e.g., SLA 72 jam setelah Submit)
base = log.groupby('case_id')['start_time'].min().rename('submit_time')
stages = stages.join(base)
stages['deadline'] = stages['submit_time'] + pd.to_timedelta(72, unit='h')
stages['arrival_pejabat'] = stages['Review_Pejabat']
stages['arrival_sign'] = stages['Sign']
stages.head(3)
"""))

cells2.append(nbf.v4.new_code_cell("""
from heapq import heappush, heappop

def simulate_queue(arrivals, service_rate_per_hour=0.4, policy='FIFO'):
    \"\"\"
    arrivals: list of (arrival_time, deadline, case_id)
    service_rate_per_hour: avg jobs/hour (mu)
    policy: 'FIFO' | 'EDD' (earliest due date) | 'AGING' (priority by waiting time)
    Returns list of (case_id, start_service, end_service)
    \"\"\"
    arrivals = sorted(arrivals, key=lambda x: x[0])
    t = arrivals[0][0] if arrivals else pd.Timestamp.now()
    i = 0
    events = []
    queue = []
    while i < len(arrivals) or queue:
        # enqueue arrivals up to current time
        while i < len(arrivals) and arrivals[i][0] <= t:
            a, d, c = arrivals[i]
            heappush(queue, (0, d, a, c))  # (priority placeholder, deadline, arrival, case)
            i += 1
        if not queue:
            # jump to next arrival
            t = arrivals[i][0]; continue
        # select job by policy
        qlist = []
        while queue:
            qlist.append(heappop(queue))
        if policy == 'FIFO':
            qlist.sort(key=lambda x: x[2])   # by arrival time
        elif policy == 'EDD':
            qlist.sort(key=lambda x: x[1])   # by deadline
        elif policy == 'AGING':
            qlist.sort(key=lambda x: (t - x[2], x[1]), reverse=True)  # older first
        # pick first
        sel = qlist.pop(0)
        # push back rest
        for item in qlist: heappush(queue, item)
        _, dline, arrive, case = sel
        service_time_h = np.random.exponential(1.0/service_rate_per_hour)
        start_svc = t
        end_svc = t + pd.to_timedelta(service_time_h, unit='h')
        t = end_svc
        events.append((case, start_svc, end_svc, dline))
    return pd.DataFrame(events, columns=['case_id','start','end','deadline'])

arrivals = list(zip(stages['arrival_pejabat'], stages['deadline'], stages.index))
res_fifo = simulate_queue(arrivals, service_rate_per_hour=0.5, policy='FIFO')
res_edd  = simulate_queue(arrivals, service_rate_per_hour=0.5, policy='EDD')
res_age  = simulate_queue(arrivals, service_rate_per_hour=0.5, policy='AGING')

def eval_schedule(df):
    wait = (df['start'] - stages.loc[df['case_id'], 'arrival_pejabat']).dt.total_seconds()/3600
    flow = (df['end'] - stages.loc[df['case_id'], 'arrival_pejabat']).dt.total_seconds()/3600
    lateness = (df['end'] - df['deadline']).dt.total_seconds()/3600
    lateness = lateness.clip(lower=0)
    return {
        'p50_flow_h': np.median(flow),
        'p95_flow_h': np.quantile(flow, 0.95),
        'lateness_rate': float((lateness>0).mean()),
        'avg_lateness_h': float(lateness.mean())
    }

print("FIFO:", eval_schedule(res_fifo))
print("EDD :", eval_schedule(res_edd))
print("AGING:", eval_schedule(res_age))
"""))

cells2.append(nbf.v4.new_markdown_cell("### Visualisasi Flow Time (CDF)"))

cells2.append(nbf.v4.new_code_cell("""
def flow_times(df, label):
    flow = (df['end'] - stages.loc[df['case_id'], 'arrival_pejabat']).dt.total_seconds()/3600
    return np.sort(flow), label

flows = []
for df, lb in [(res_fifo,'FIFO'), (res_edd,'EDD'), (res_age,'AGING')]:
    x, lb = flow_times(df, lb)
    flows.append((x, lb))

plt.figure(figsize=(7,5))
for x, lb in flows:
    y = np.arange(1, len(x)+1)/len(x)
    plt.plot(x, y, label=lb)
plt.xlabel('Flow time (hours)'); plt.ylabel('CDF'); plt.title('Flow Time CDF by Policy')
plt.legend(); plt.tight_layout(); plt.show()
"""))

cells2.append(nbf.v4.new_markdown_cell("## 4. Rekomendasi & Next Steps\n"
"- Pilih kebijakan yang meminimalkan **p95 flow time** & **lateness rate**.\n"
"- Lanjutkan dengan **tuning** (PSO/GA) atas parameter prioritas/svc-rate per resource.\n"
"- Validasi menggunakan data nyata & uji **pre/post** di produksi."))

nb2.cells = cells2
nb2_path = "/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/IM2_Optimisasi_Alur_ESign_Baseline.ipynb"
with open(nb2_path, "w", encoding="utf-8") as f:
    nbf.write(nb2, f)

nb1_path, nb2_path, "/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/faq_tickets_sample.csv", "/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/policies_corpus.csv", "/Users/wardana/Projects/wardana/chatgpt-python-scripts/notebook-baseline-ai-case/esign_event_log_sample.csv"
