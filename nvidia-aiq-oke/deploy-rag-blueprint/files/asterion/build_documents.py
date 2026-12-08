from pathlib import Path
import json, hashlib, zipfile
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader

ROOT=Path(__file__).parent/'staging/nvidia-aiq-asterion-20261208/nvidia-aiq-oke'
OUT=Path(__file__).parent if Path(__file__).name=='build_documents.py' else ROOT/'deploy-rag-blueprint/files/asterion'
OUT.mkdir(parents=True,exist_ok=True)
DOCS=[
 dict(file='asterion-incident-report.pdf',id='AR-IR-017',rev='B',title='Cooling incident investigation',subtitle='Evidence for the next engineering review',
 sections=[
 ('Scope and snapshot','Asterion Racing is fictional. This workshop fixture describes cars AR-01 and AR-02 at engineering-review snapshot S1, 30 November 2026 at 09:00 UTC. S1 is before the proposed cooling-kit inspections. It is not the later keynote snapshot in which tested kits have been delivered.'),
 ('Observed symptoms','Both cars exceeded the fixture operating limit of 110 degrees Celsius during the final sustained-load segment of prepared run RUN-017. Peak coolant temperatures were 113 degrees Celsius for AR-01 and 112 degrees Celsius for AR-02. Drivers reduced power. These values are synthetic teaching data, not measurements from real cars.'),
 ('Engineering assessment','The engineer report identifies restricted airflow through the cooling inlet as a likely contributor to overheating. The temperature readings establish an over-limit condition; they do not prove the root cause. No instrumented physical test establishing a single root cause is included in this packet.'),
 ('Next decision','Compare the three cooling options using AR-SIM-042 revision A. A qualifying option must remain at or below 110 degrees Celsius under condition set CS-017. Among qualifying options, prefer the smallest added mass. This is a recommendation to advance a design for sourcing, not approval to install or operate it.'),
 ('Evidence boundary','Use EC-204 revision C for the Design B mounting and inspection requirements. This incident report contains no completed mounting-inspection record, leak-test result, engineering release, installation record, or final track-check result. Absence of a result is not a recorded test failure.')]),
 dict(file='asterion-simulation-comparison.pdf',id='AR-SIM-042',rev='A',title='Cooling design comparison',subtitle='Prepared simulation evidence - no simulation is run in the lab',
 sections=[
 ('Evaluation scope','This fictional comparison belongs to Asterion Racing snapshot S1, 30 November 2026 at 09:00 UTC. The rows are prepared simulation results for design revisions A.1, B.2 and C.1. The workshop retrieves these results; it does not execute a solver, CFD simulation, or physical vehicle test.'),
 ('Conditions and decision rule','Condition set CS-017 holds ambient temperature at 32 degrees Celsius and uses the same sustained-load, ten-lap duty profile, coolant configuration, and measurement definition for all three prepared runs. Compare maximum coolant temperature with the fixture limit of 110 degrees Celsius. Choose the lowest added mass among options that satisfy that limit. Do not generalize this result to unevaluated ambient temperatures, duty profiles, or design revisions.'),
 ('TABLE',[
 ['Design / revision','Run reference','Peak coolant','Added mass','Cooling limit'],
 ['A / A.1','SIM-042-A','112 deg C','0.0 kg','Not met'],
 ['B / B.2','SIM-042-B','108 deg C','0.4 kg','Met'],
 ['C / C.1','SIM-042-C','107 deg C','1.1 kg','Met']]),
 ('Recorded interpretation','Design A reproduces the over-limit condition. Designs B and C meet the simulated cooling requirement under CS-017. Design B is the lower-weight qualifying option: 0.4 kg added mass versus 1.1 kg for C, a 0.7 kg difference. Recommend advancing B.2 for sourcing, subject to EC-204 requirements.'),
 ('Limits of this evidence','These rows do not establish real-world cooling performance, reliability, production cost, supplier availability, completed inspections, or race readiness. A sourcing recommendation is not an engineering release. For Design B prerequisites and missing records, retrieve EC-204 revision C.')]),
 dict(file='asterion-ec204-test-plan.pdf',id='EC-204',rev='C',title='Design B change and inspection plan',subtitle='Current requirements at engineering-review snapshot S1',
 sections=[
 ('Controlled scope','This fictional workshop plan applies to Asterion Racing Design B revision B.2, cooling-kit assembly CK-B2. Snapshot S1 is 30 November 2026 at 09:00 UTC, before kit inspection and release. Revision C is the current requirements reference within this packet; no superseded test-plan revision is included.'),
 ('Required change','Design B requires a revised mounting bracket BR-B2. Verify the bracket identity and the applicable design revision before inspection. The simulated result in AR-SIM-042 revision A supports advancing B for sourcing under CS-017; it does not waive the bracket, inspection, or release requirements.'),
 ('TABLE',[
 ['Requirement','Required evidence','Status at S1'],
 ['Mounting inspection','Record linking kit ID, BR-B2, B.2, inspection outcome, date and reviewer','No completed record supplied'],
 ['Leak test','Record linking kit ID, B.2, approved test procedure, outcome, date and reviewer','No completed result supplied']]),
 ('Release and readiness','Before engineering release, both required checks need accepted results for the applicable kit and design revision, followed by recorded engineering approval. Installation and final track checks remain separate gates. This packet supplies no kit-level accepted results, engineering-release record, installation evidence, or final track-check result. Race readiness therefore cannot be verified from the packet.'),
 ('How to handle missing evidence','A missing mounting-inspection record or leak-test result is unknown, not a failed test. Identify the missing evidence and leave the release decision open. Do not invent an approval, infer that a test passed from the simulation, or treat a later scenario snapshot as evidence for S1.'),
 ('Workshop boundary','This is a fictional requirements summary for retrieval practice, not an executable maintenance procedure. Operating pressures, durations, torque settings, and real acceptance procedures are intentionally not supplied. Do not use it to build, test, or operate equipment.')])
]

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='DocTitle',fontName='Helvetica-Bold',fontSize=24,leading=27,textColor=colors.HexColor('#132A35'),spaceAfter=9))
styles.add(ParagraphStyle(name='Deck',fontName='Helvetica',fontSize=11,leading=14,textColor=colors.HexColor('#47616D'),spaceAfter=15))
styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=11,leading=14,textColor=colors.HexColor('#132A35'),spaceBefore=11,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='Copy',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=3))
styles.add(ParagraphStyle(name='Cell',fontName='Helvetica',fontSize=9,leading=12))
styles.add(ParagraphStyle(name='HeadCell',fontName='Helvetica-Bold',fontSize=9,leading=12,textColor=colors.white))

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#CBD5DA'));canvas.line(42,41,A4[0]-42,41)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#47616D'))
    canvas.drawString(42,28,'ASTERION RACING  |  FICTIONAL WORKSHOP EVIDENCE  |  SNAPSHOT S1')
    canvas.drawRightString(A4[0]-42,28,str(doc.page))

if (OUT/'engineering-source.json').exists():
    DOCS=json.loads((OUT/'engineering-source.json').read_text(encoding='utf-8'))['documents']
index=[]
for d in DOCS:
    path=OUT/d['file']; story=[]
    story.append(Paragraph('ASTERION RACING / ENGINEERING EVIDENCE',styles['Section']))
    story.append(Paragraph(d['title'],styles['DocTitle']))
    story.append(Paragraph(d['subtitle'],styles['Deck']))
    story.append(Paragraph(f"Document {d['id']} &nbsp; | &nbsp; Revision {d['rev']} &nbsp; | &nbsp; 30 November 2026",styles['Copy']))
    for title,body in d['sections']:
        if title=='TABLE':
            n=len(body[0]); widths=([100,102,93,80,115] if n==5 else [105,235,150])
            rows=[[Paragraph(c,styles['HeadCell'] if i==0 else styles['Cell']) for c in row] for i,row in enumerate(body)]
            table=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#132A35')),('BACKGROUND',(0,1),(-1,-1),colors.HexColor('#F1F5F6')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),0.4,colors.HexColor('#CBD5DA'))]))
            story.extend([Spacer(1,12),table,Spacer(1,3)])
        else:
            story.extend([Paragraph(title,styles['Section']),Paragraph(body,styles['Copy'])])
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=34,bottomMargin=55,invariant=1,title=f"Asterion Racing {d['id']} revision {d['rev']} - {d['title']}",author='Oracle LiveLabs workshop team').build(story,onFirstPage=footer,onLaterPages=footer)
    r=PdfReader(path); text='\n'.join(p.extract_text() for p in r.pages)
    assert d['id'] in text and 'fictional' in text.lower()
    index.append({'filename':d['file'],'document_id':d['id'],'revision':d['rev'],'pages':len(r.pages),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(OUT/'engineering-source.json').write_text(json.dumps({'scenario':'Asterion Racing','snapshot':'S1, 2026-11-30T09:00:00Z','fictional':True,'documents':DOCS},indent=2)+'\n',encoding='utf-8')
(OUT/'document-index.json').write_text(json.dumps(index,indent=2)+'\n',encoding='utf-8')
with zipfile.ZipFile(OUT/'asterion-engineering-documents.zip','w',zipfile.ZIP_DEFLATED) as z:
    for d in DOCS:z.write(OUT/d['file'],d['file'])
print(json.dumps(index,indent=2))
