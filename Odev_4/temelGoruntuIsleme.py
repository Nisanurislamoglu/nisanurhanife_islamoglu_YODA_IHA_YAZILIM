from collections import deque
import time
import cv2 as cv


KAYNAK = 'videolar/spn.mp4' 

# OpenCV'nin hazır yüz tanıma (Haar Cascade) modelini kullandım
cascade_path = cv.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv.CascadeClassifier(cascade_path)  # pylint: disable=no-member

if face_cascade.empty():
    raise RuntimeError("Yüz tanıma modeli yüklenemedi!")

cap = cv.VideoCapture(KAYNAK)  # pylint: disable=no-member
if not cap.isOpened():
    raise RuntimeError(f"Video açılamadı: {KAYNAK}")


merkez_noktalar = deque(maxlen=60) # Son 60 merkez noktayı tutacak kuyruk

tespit_baslangic = None

while True:
    ok, frame = cap.read()
    if not ok:
        break

    h_frame, w_frame, _ = frame.shape
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)  # pylint: disable=no-member

    # Yüz tespiti için olan kısım
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )

    if len(faces) > 0:
        # Yüz tespit edildi
        if tespit_baslangic is None:
            tespit_baslangic = time.perf_counter()

        gecen_sure = time.perf_counter() - tespit_baslangic

        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

        # box çiz
        cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)  # pylint: disable=no-member

        # Merkez koordinatları hesapla ve işaretle
        cx = x + w // 2
        cy = y + h // 2
        cv.circle(frame, (cx, cy), 5, (0, 0, 255), -1)  # pylint: disable=no-member
        merkez_noktalar.append((cx, cy))

        # Sol üst köşeye merkez koordinatları yazdırdık
        merkez_yazi = f"Merkez: ({cx}, {cy})"
        cv.putText(  # pylint: disable=no-member
            frame,
            merkez_yazi,
            (15, 35),
            cv.FONT_HERSHEY_SIMPLEX,  # pylint: disable=no-member
            0.75,
            (255, 255, 0),
            2,
        )

        # Sağ üst köşeye tespit süresi sayacı yazdırıdık
        sure_yazi = f"Sure: {gecen_sure:.1f}s"
        (text_w, _), _ = cv.getTextSize(  # pylint: disable=no-member
            sure_yazi, cv.FONT_HERSHEY_SIMPLEX, 0.75, 2  # pylint: disable=no-member
        )
        cv.putText(  # pylint: disable=no-member
            frame,
            sure_yazi,
            (w_frame - text_w - 15, 35),
            cv.FONT_HERSHEY_SIMPLEX,  # pylint: disable=no-member
            0.75,
            (0, 255, 255),
            2,
        )
    else:
        # Yüz kamera açısında kaybolduğu durum
        tespit_baslangic = None
        sure_yazi = "Sure: 0.0s"
        (text_w, _), _ = cv.getTextSize(  # pylint: disable=no-member
            sure_yazi, cv.FONT_HERSHEY_SIMPLEX, 0.75, 2  # pylint: disable=no-member
        )
        cv.putText(  # pylint: disable=no-member
            frame,
            sure_yazi,
            (w_frame - text_w - 15, 35),
            cv.FONT_HERSHEY_SIMPLEX,  # pylint: disable=no-member
            0.75,
            (180, 180, 180),
            2,
        )

    # Son 60 merkez noktayı çizgilerle birleştirmek için olan kısım
    for i in range(1, len(merkez_noktalar)):
        if merkez_noktalar[i - 1] is None or merkez_noktalar[i] is None:
            continue
        # Yeni noktalara doğru kalınlığı/tonu biraz daha belirgin yapabiliriz
        kalinlik = max(1, int((i / len(merkez_noktalar)) * 4))
        cv.line(  # pylint: disable=no-member
            frame,
            merkez_noktalar[i - 1],
            merkez_noktalar[i],
            (255, 0, 255),
            kalinlik,
        )  # pylint: disable=no-member

    cv.imshow("Yuz Takip Uygulamasi", frame)  # pylint: disable=no-member

    # 'q' veya 'd' tuşuna basılırsa çık
    tus = cv.waitKey(1) & 0xFF  # pylint: disable=no-member
    if tus == ord("q") or tus == ord("d"):
        break

cap.release()
cv.destroyAllWindows()  # pylint: disable=no-member