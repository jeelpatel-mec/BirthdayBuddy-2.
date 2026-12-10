BirthdayBuddy v1.10.0  (Fast Drop merge + naya Bluetooth animation + bug fixes)

GitHub repo ke root me ye 4 files upload karo (same naam se, purani ko replace karo):
  1. index.html          (poora app: Fast Drop + naya animation + fixes)
  2. package.json        (haptics plugin + auto-hook add hua)
  3. bb_hook.py          (naya, chhota helper)
  4. bb_native_extra.py  (naya, chhota helper)
  5. README.txt          (sirf padhne ke liye)

ZAROORI: setup_android.py ko mat badlo, mat delete karo. Is zip me wo jaan-boojh kar nahi hai, kyunki tumhari repo wali
setup_android.py me Fast Drop ka Bluetooth (native) code hai. google_client_id.txt, bb-debug.keystore aur build.yml ko bhi mat chhuo.
piano.mp3 pehle se repo me hai, dobara daalne ki zaroorat nahi.
Upload (commit) karte hi Actions me APK build hoga. Naya APK purane ke upar install ho jayega.

Naya kya hai (v1.10.0):
  1. Dono versions merge: Fast Drop (onboarding, Fast Drop naam, auto-reply, birthday share) + meri v1.9.7/v1.9.8 ki
     cheezen (pehli baar notification permission, alarm jaisa reminder, halka music, lag fixes).
  2. Bluetooth share animation naya: touch par halka vibrate, upar se glowing wave, card upar utha ke tairta hai, chhote
     glowing dots upar uthte hain, confirm hote hi card chamak ke upar ud jata hai (sparkle trail), phir check mark + sparkle
     burst + success vibrate. Receive karne wale phone par glowing orb + dots dikhte hain, aur card bounce ke saath aata hai.
  3. Bug fixes:
     - Receive karte waqt "Receiving..." screen atak jati thi aur aaya hua profile uske peeche chhup jata tha. Ab profile
       aate hi wahi card dikhta hai; transfer fail ho to screen khud band hoti hai (30 sec safety bhi).
     - Send fail hone par wo phone "done" ginta tha aur dobara try nahi hota tha. Ab sirf confirm hone par done maana jata hai.
     - Settings me naam likhne ke baad "Allow Bluetooth" button turant nahi aata tha. Ab aata hai (typing bina rukawat).
     - Photo ab chhoti (192px) banti hai, Bluetooth par jaldi aur bharose se jati hai.
     - Vibration: Bluetooth touch par screen ko ungli nahi lagti, isliye browser vibrate block kar deta tha. Ab phone ka
       apna haptics plugin use hota hai.
     - PIN lock lagi ho to koi share/receive screen lock ke upar nahi aati. Heavy blur hata diya (lag kam).
  4. Reminder reliability (v1.9.7 wali) ko tumhari setup_android.py ko chhue bina wapas joda: bb_hook.py npm install ke
     time ek line add karta hai jo bb_native_extra.py ko chalati hai (alarm phone ko jagaye, battery setting wale buttons).

Zaroor padho (sach):
  - Bluetooth asli do phone par hi test ho sakta hai. Maine yahan nakli (mock) Bluetooth se poora flow, animation, error,
    PIN lock sab test kiya (85/85 pass), lekin real Bluetooth ka behaviour tumhare do phone par hi pata chalega.
  - Naya native hissa (bb_native_extra.py) sirf stub se compile-check hua hai. Agar GitHub build fail ho to Actions log me
    "[bb-extra]" ya "[bb-hook]" wali lines bhejna, ya package.json me "postinstall" wali line hata dena.
  - Pehli baar app kholne par "Set up your profile" sheet aati hai (naam, birthday, photo). Back dabane par band ho jati hai.
