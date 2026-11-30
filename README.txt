BirthdayBuddy v1.9.0  (Naye buttons aur celebration animations)

GitHub repo ke root me in 5 files ko upload karo (same naam se, purani ko replace karo):
  1. index.html
  2. package.json
  3. setup_android.py
  4. piano.mp3          (12 MB, wahi purani file. Pehle upload kar di ho to dobara zaruri nahi)
  5. README.txt        (sirf padhne ke liye, repo me na dalo to bhi chalega)

google_client_id.txt, build.yml aur baaki files ko mat chhuo.
Upload (commit) karte hi Actions me APK build hoga. Naya APK purane ke upar install ho jayega.

Home screen ka layout wahi hai. Naya kya hai:
  - Har button dabane par squish hota hai, ripple aati hai, chhodne par spring ke saath wapas.
  - Send wish dabao: paper plane udta hai aur check bante hi "Sent". Copy dabao: check draw hota hai.
  - Favorite karo: dil (hearts) phat ke bikharte hain.
  - Neeche tab bar me chamakta pill ek tab se doosre tab tak liquid ki tarah kheenchta hai.
  - Switch dabane par knob lamba hota hai, rang bhar jata hai, aur Reminders ON karne par ghanti bajti hai.
  - Birthday ke din: do cannon se confetti, flash aur "Happy Birthday <naam>!", phir 3 fireworks (ring, heart, flower).
  - Today card par ungli ghumao: sparkle trail. Card tap karo: rocket.
  - Next up ka countdown odometer ki tarah ghoomta hai aur ring bharti hai. Kal birthday ho to ring sunehri.
  - Hero card 3D me halka tairta hai, ungli ke saath jhukta hai, chamak chalti hai.
  - Aaj ke birthday waale ke avatar par glow: pulse rings, ghoomte sitare, party hat.
  - Greeting card banao: gift box khulta hai, lid udta hai, card bahar aata hai (tap karke skip kar sakte ho).
  - List ki rows blur se sharp hoke ek ke baad ek aati hain, days ginti 0 se upar chadhti hai.

Bug fix: Today card ke upar ek khaali pill jaisi patti dikhti thi (aur confetti usi me atka rehta tha). Hata di.
Slow phone par celebration atakne lage to app khud confetti kam kar deti hai.
