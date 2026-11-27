import pandas as pd
import re

def get_id(x):
    m = re.search(r'[a-p]{32}', str(x))
    return m.group(0) if m else str(x)

df_statis = pd.read_csv(r'E:\Kuliah\Skripsi\Semhas\extension\see-detector\Hasil_Analisis_Baru\see_report_20261008_093239.csv')
df_statis['clean_id'] = df_statis['extension_id'].apply(get_id)

df_traffic = pd.read_csv(r'E:\Kuliah\Skripsi\Semhas\extension\see-detector\Hasil_Analisis_Baru\traffic_aman_v13.csv')

# Ambil semua 31 yang diekstrak tadi
my_ids = set([
    'migomhggnppjdijnfkiimcpjgnhmnale', 'jomhcfmjbfkigcepcfkcpknnppmdopmc', 'kdappijekicdbempkjaahnnmkookhfnj',
    'hbhjcmcbihinkdghhbhcgoediddnimdp', 'npapjbliocdhineglcjkmmmaddpgeono', 'gcplhmogdjioeaenmehmapbdonklmdnc',
    'ehomdgjhgmbidokdgicgmdiedadncbgf', 'pkaglmndhfgdaiaccjglghcbnfinfffa', 'hmdmhilocobgohohpdpolmibjklfgkbi',
    'ibkclpciafdglkjkcibmohobjkcfkaef', 'kabafodfnabokkkddjbnkgbcbmipdlmb', 'cdnapgfjopgaggbmfgbiinmmbdcglnam',
    'boapjdphamdkfjfdibbdpcemcdncfhjf', 'okpndnhlmanejgfjlkpmgnebmeehakik', 'eigiefcapdcdmncdghkeahgfmnobigha',
    'bfafldbloncllehfiaflmmjhohiobfmo', 'kinfihfgknmecicjmadebldjeknakbpj', 'kdgpnlmocdpeckamipkkdblnfcpkgbno',
    'pihphjfnfjmdbhakhjifipfdgbpenobg', 'lodcanccmfbpjjpnngindkkmiehimile', 'mfcbionkkeneafiinickfojmcalhflgf',
    'odfaaonbinobeomfaaepmjjhodelkkke', 'ihlcfcchhdcelhnganmnchjjcmpicddi', 'mpkkcddegpblmobincjkbpgfcbejjbcp',
    'ddkogamcapjjcjpeapeagfklmaodgagk', 'daabpdmgkghdbfljmeahnplkcldbeefg', 'fonfeflegdnbhkfefemcgbdokiinjilg',
    'acnonhmkejidodnppipkffhfjbfiogha', 'gbbnddjfcllebfcnihfgmdplgaiejepc', 'ibbpaphbbbabnmmllpdlmcfihhkahgai',
    'ekjhggmngmlemlalphejlafdmldloanb', 'kicmpbbbloliabpbfkfcmflbmlcakeck', 'hgeljhfekpckiiplhkigfehkdpldcggm',
    'iggpfpnahkgpnindfkdncknoldgnccdg'
])

my_statis = df_statis[df_statis['clean_id'].isin(my_ids)]
print(f'Total ditemukan di statis: {len(my_statis)}')

wildcard_count = 0
for idx, row in my_statis.iterrows():
    if row['has_wildcard_cs'] == True:
        wildcard_count += 1
        print(f"[+] {row['clean_id']} -> YES Wildcard CS")
        
        # Cek dinamisnya
        dyn = df_traffic[df_traffic['extension_id'] == row['clean_id']]
        if len(dyn) > 0:
            print(f"    - Ada traffic! {len(dyn)} requests. Domains: {list(dyn['domain'].unique())}")
        else:
            print("    - Tidak ada traffic")
            
print(f"\nTotal ekstensi (dari data baru) yang punya wildcard: {wildcard_count}")
