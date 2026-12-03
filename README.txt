BirthdayBuddy v1.9.6

GitHub repo ke root me in 5 files ko upload karo (same naam se, purani ko replace karo):
  1. index.html
  2. package.json
  3. setup_android.py   (IMPORTANT: nayi notification awaaz isi file me hai, ise zaroor replace karo)
  4. piano.mp3          (12 MB, wahi purani file. Pehle upload kar di ho to dobara zaruri nahi)
  5. README.txt        (sirf padhne ke liye)

google_client_id.txt, bb-debug.keystore aur build.yml ko mat chhuo.
Upload (commit) karte hi Actions me APK build hoga. Naya APK purane ke upar install ho jayega.

Naya kya hai (v1.9.6):
  1. Nayi reminder notification awaaz: narm 4-note bell chime (2.5 second). Notification channel naya hai ("bb2"),
     isliye purani silent channel hata di jati hai. Reminders screen me "Test it" dabake awaaz suno.
     Awaaz ka volume phone ke notification volume se chalta hai.
  2. Aaj kisi ka birthday/anniversary ho to app khulte hi animated popup aata hai: balloons, confetti, photo ya
     initials, party hat, age badge, "Happy Birthday!" ke letters ek ek karke, naam, Send wish aur Details button.
     Ek se zyada log hon to swipe karke sab dekh sakte ho (neeche dots). Close button, bahar tap ya back button se band.
     Din me ek hi baar apne aap aata hai. Reminder notification par tap karo to dobara aata hai.
     Dobara dekhna ho to Today card ke balloons/gift par tap karo.
  3. Naya log add karte waqt wahi naam + wahi date pehle se saved ho to ab "Already saved" ka message aata hai.
  4. Choti sudhaar: popup ke saath purane fixes bhi (v1.9.5 piano slow, v1.9.4 29 Feb, v1.9.3 Send a wish ek card).
