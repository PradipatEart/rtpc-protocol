# Real-Time Push Chat (RTPC) Protocol
**Course:** 01418351 Computer Networks (Socket Programming)  
**Author:** ประดิพัทธ์ ทับทองดี (6710405036)

---

## 1. Submission Files
รายการไฟล์สำหรับส่งโครงงาน:

* **[Network Protocol.pdf](./Network%20Protocol.pdf)** - เอกสารรายงานการออกแบบโปรโตคอล
* **[server.py](./server.py)** - Source Code สำหรับรันเซิร์ฟเวอร์
* **[client.py](./client.py)** - Source Code สำหรับรันไคลเอนต์
* **Video Presentation:** [Link](https://youtu.be/odvnQCibUU0)
* **Slide Presentation:** [Canva Link](https://canva.link/g0jj3kpoyvra3re)

## 2. How to Run

**ขั้นตอนที่ 1: เปิดเซิร์ฟเวอร์ (Server)**
เปิดหน้าต่าง Terminal ขึ้นมา แล้วรันไฟล์เซิร์ฟเวอร์เพื่อสแตนด์บายรอรับการเชื่อมต่อ (พอร์ต 65432):
```bash
python server.py
```

**ขั้นตอนที่ 2: เปิดไคลเอนต์ (Client)**
เปิดหน้าต่าง Terminal ใหม่ (สามารถเปิดหลายหน้าต่างเพื่อจำลองผู้ใช้งานหลายคนได้) แล้วรันคำสั่ง:
```bash
python client.py
```