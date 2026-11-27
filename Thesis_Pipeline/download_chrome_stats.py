import os
import urllib.request
import zipfile
import shutil

base_dir = r'E:\Kuliah\Skripsi\Semhas\extension\see-detector'
target_dir = os.path.join(base_dir, 'data', 'extracted', 'kandidat_aman_baru_v13')
os.makedirs(target_dir, exist_ok=True)

# 33 ID Ekstensi baru yang belum ada di dataset lama
ext_ids = [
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
]

def download_and_extract_crx(ext_id, extract_to):
    url = f"https://clients2.google.com/service/update2/crx?response=redirect&prodversion=91.0&acceptformat=crx2,crx3&x=id%3D{ext_id}%26uc"
    crx_path = os.path.join(target_dir, f"{ext_id}.crx")
    ext_folder = os.path.join(extract_to, ext_id)
    
    if os.path.exists(ext_folder):
        print(f"[-] {ext_id} sudah diekstrak. Melewati.")
        return True
        
    try:
        print(f"[*] Mendownload {ext_id}...")
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req) as response, open(crx_path, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
            
        print(f"[*] Mengekstrak {ext_id}...")
        os.makedirs(ext_folder, exist_ok=True)
        # CRX file is a ZIP with a custom header. zipfile can usually read it if we just open it.
        try:
            with zipfile.ZipFile(crx_path, 'r') as zip_ref:
                zip_ref.extractall(ext_folder)
        except zipfile.BadZipFile:
            # Jika gagal, potong header CRX (biasanya beberapa byte di awal) lalu coba lagi.
            # Ini cara kasar tapi sering berhasil untuk CRXv3
            with open(crx_path, 'rb') as f:
                data = f.read()
            # Mencari signature PK (zip)
            zip_start = data.find(b'PK\x03\x04')
            if zip_start != -1:
                zip_data = data[zip_start:]
                tmp_zip = crx_path + ".zip"
                with open(tmp_zip, 'wb') as f_zip:
                    f_zip.write(zip_data)
                with zipfile.ZipFile(tmp_zip, 'r') as zip_ref:
                    zip_ref.extractall(ext_folder)
                os.remove(tmp_zip)
            else:
                print(f"[!] Gagal menemukan header ZIP pada {ext_id}")
                return False
                
        os.remove(crx_path)
        print(f"[V] Selesai: {ext_id}")
        return True
    except Exception as e:
        print(f"[X] Gagal memproses {ext_id}: {e}")
        return False

print(f"Mulai memproses {len(ext_ids)} ekstensi baru...")
success_count = 0
for eid in ext_ids:
    if download_and_extract_crx(eid, target_dir):
        success_count += 1
        
print(f"\nSelesai! Berhasil mengunduh dan mengekstrak {success_count}/{len(ext_ids)} ekstensi.")
print(f"Folder tujuan: {target_dir}")
