"""Rezolv fixes applied on top of the generated engines (re-run after any engine regeneration).
1. Bucket X (up4): repair the corrupted 'XXNOMATCHXX' close line.
2. Link actions use the @||name|| format: send_payment_link, resend_payment_link, send_nach_registration_link."""
import re,pathlib
E=pathlib.Path(__file__).resolve().parents[1]/'engine'
import shutil
for n in ['up','bptp','pdm','npa']:
    f=E/(n+'.js');s=(E/'raw'/(n+'.js')).read_text(encoding='utf-8');o=None
    if n=='npa': shutil.copy(E/'raw'/'npa.js',f); print(n,'copied (already emits @||..||)'); continue
    s=s.replace('XXNOMATCHXXredit score गिरता रहेगा।','पर इतना ध्यान रखिए — आपका outstanding @{{total_due}} बढ़ता रहेगा और credit score गिरता रहेगा।')
    for v in ['send_payment_link','resend_payment_link','send_nach_registration_link']:
        s=re.sub(r'(?<![A-Za-z_|])`?'+v+r'`?(?!\|)','@||'+v+'||',s)
    f.write_text(s,encoding='utf-8'); print(n,'written')
