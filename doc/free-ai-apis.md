เรียบเรียงและแก้จุดที่พังในเอกสารให้พร้อมใช้งาน (เก็บ conflict marker ออก จัดโค้ดให้สะอาด และใส่หมายเหตุเรื่องโควตา/SDK ที่อาจเปลี่ยนตามช่วงเวลา เพื่อให้ทีมตรวจซ้ำก่อนล็อกตัวเลขใน docs)
# 🤖 Free AI APIs สำหรับพัฒนาและทดสอบ

ในโปรเจกต์ **Crystal Castle** เราใช้หลายผู้ให้บริการสำหรับสร้าง Prompt/Caption และทดลองเวิร์กโฟลว์ AI ด้านล่างนี้คือสรุปตัวเลือกที่มี Free Tier หรือเครดิตเริ่มต้นสำหรับงาน dev/test พร้อมจุดที่ควรระวัง

---

## 📊 เปรียบเทียบ Free AI APIs

| API | Free Limit (อ้างอิงตามโน้ตเดิม) | จุดเด่น | ข้อจำกัด / ข้อควรระวัง |
| --- | --- | --- | --- |
| **Google Gemini API** | 1,500 req/day (Flash), 1M TPM | Multimodal, context ยาว, ตั้งค่าผ่าน AI Studio ได้ง่าย | โควตาและชื่อรุ่นเปลี่ยนได้ตาม tier/ภูมิภาค ควรตรวจใน console |
| **Groq Cloud** | ~14,400 req/day (บางรุ่น) | ความเร็วสูงด้วย LPU | Rate limit เปลี่ยนได้ตามรุ่นและโหลด |
| **OpenRouter** | 50 req/day (โมเดลฟรี) | รวมหลายโมเดล, รูปแบบใกล้เคียง OpenAI | Latency แปรผันตาม upstream provider |
| **Together AI** | เครดิตเริ่มต้น (ตามโปรโมชัน) | มีโมเดล open-source ให้เลือกมาก | เครดิตหมดแล้วต้องตั้ง billing |
| **Hugging Face Serverless** | จำกัดตาม rate limit | เข้าถึงโมเดลเฉพาะทาง | อาจมี cold start |
| **Cloudflare Workers AI** | 10,000 neurons/day | ผูกกับ edge/workers ได้สะดวก | เหมาะกับสถาปัตยกรรมบน Cloudflare |
| **GitHub Models** | จำกัดสำหรับทดลอง | ทดสอบโมเดลใน workflow/IDE ได้ไว | ไม่เหมาะกับการพึ่งพาเป็น production SLA |

> **หมายเหตุเรื่องความสดของตัวเลข:** ตัวเลขโควตาและราคาในตารางอ้างอิงจากโน้ตเดิมของทีม (ไม่ได้ยืนยันสดแบบเรียลไทม์) ก่อนล็อกสเปกหรือทำ failover จริงให้เช็กหน้าโควตาของแต่ละผู้ให้บริการอีกครั้ง

---

## 🔑 วิธีเริ่มต้นสำหรับ Gemini API (แนะนำ)

1. ไปที่ [Google AI Studio](https://aistudio.google.com/) และลงชื่อเข้าใช้
2. สร้าง API Key และเก็บไว้ใน `GEMINI_API_KEY` (ฝั่ง server เท่านั้น — ห้ามใช้ `NEXT_PUBLIC_`)
3. ติดตั้ง SDK ตามชุดที่โปรเจกต์ใช้งาน (ตรวจ `package.json` ก่อนว่าใช้แพ็กเกจใดเป็นมาตรฐาน)
4. ตัวอย่างการเรียกใช้งานในฝั่ง Server / API Route:

```javascript
import { GoogleGenerativeAI } from '@google/generative-ai'

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY)
const model = genAI.getGenerativeModel({ model: 'gemini-2.5-flash' })
const result = await model.generateContent('Your prompt')

🛠️ แนวทางใช้คู่กับ Crystal Castle
 * ลำดับ Failover: ให้สอดคล้องกับเอกสาร Environment Variables และ vercel.json (เช่น Groq -> Gemini -> OpenAI เฉพาะตัวแปรที่โค้ดรองรับจริง)
 * ความปลอดภัย: เก็บคีย์ทั้งหมดไว้ใน environment variables ของ server/Vercel และเปิด NEXT_PUBLIC_USE_MOCK=true เมื่อต้องการเทสโดยไม่แตะโควตาจริง

### สิ่งที่แก้ไขจากต้นฉบับ
* **เคลียร์ Git merge conflict:** ลบ `fix/api-env-and-groq`, `HEAD`, `=======`, `>>>>>>> 9302e36` และจัด indent ของโค้ด JavaScript ใหม่
* **ปรับข้อความให้ระมัดระวังขึ้น:** ระบุชัดว่าตัวเลข free tier เป็นค่าอ้างอิงจากโน้ตเดิม (ไม่การันตีว่ายังเท่าเดิมในปัจจุบัน) และย้ำเรื่องการแยกคีย์ฝั่ง server
* **จัดตารางให้สอดคล้องกับ Markdown:** ใช้รูปแบบ separator มาตรฐานและคำอธิบายที่สั้นลงเพื่อให้อ่านไว

อยากให้เพิ่มส่วน **เช็ก health / fallback แบบสั้นๆ** หรือปรับให้ตรงกับ SDK ที่ใช้จริงใน repo นี้ไหมครับ?

