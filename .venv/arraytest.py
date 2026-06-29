import pandas as pd
import requests
from bs4 import BeautifulSoup
import json

molecules = ['Aspirin', 'Caffeine', 'Ibuprofen', 'Dopamine', 'Sertraline', 'Valproic acid', 'Acetone', 'Ethanol']
formula, mw, inchi, inchikey, cas_number, source_url, smiles = [], [], [], [], [], [], []
url_template = 'https://webbook.nist.gov/cgi/cbook.cgi?Name=XXX&Units=SI'
for molecule in molecules:
    mol = molecule.replace(' ','+')
    url = url_template.replace('XXX', mol+'+')
    source_url.append(url)
    response = requests.get(url)
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        script = soup.find_all('script')
        lis = soup.find_all('li')
        for li in lis:
            if li.text and 'CAS Registry Number' in li.text:
                cas = li.text.replace('CAS Registry Number', '').strip()
                cas.replace('CAS Registry Number : ', '')
                cas = str(cas)
                cas2 = ''
                for i in cas:
                    if i in '123456789-':
                        cas2 += i
                cas_number.append(cas2)
        for script in script:
            if script.text and 'molecularWeight' in script.text:
                data = json.loads(script.string)
                mw.append(data.get('molecularWeight'))
                formula.append(data.get('molecularFormula'))
                inchikey.append(data.get('inChIKey'))
                inchi.append(data.get('inChI'))
for molecule in molecules:
    mol = molecule.replace(' ','')
    url = 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/XXX%20/property/CanonicalSMILES/JSON'
    response = requests.get(url.replace('XXX', mol))
    if response.status_code == 200:
        smile = response.json()
        smile = smile['PropertyTable']['Properties'][0]['ConnectivitySMILES']
        smiles.append(smile)
df = {
    'name': molecules,
    'formula': formula,
    'mw': mw,
    'inchi': inchi,
    'inchikey': inchikey,
    'cas': cas_number,
    'smiles': smiles,
    'source': source_url
}
df = pd.DataFrame(df)
df.to_csv('data.csv')