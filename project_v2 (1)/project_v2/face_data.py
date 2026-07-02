import cv2
import os
import numpy as np

dataset_path = "./face_dataset/"
os.makedirs(dataset_path, exist_ok=True)


def getfacedata(file_name):

    cap = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_alt.xml"
    )

    faces_list = []
    skip = 0

    cv2.namedWindow("Face Scan", cv2.WINDOW_NORMAL)

    while True:

        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        display = frame.copy()

        if len(faces) > 0:

            faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)

            x, y, w, h = faces[0]

            x1, y1 = max(0, x - 5), max(0, y - 5)
            x2, y2 = x + w + 5, y + h + 5

            face_crop = frame[y1:y2, x1:x2]
            face_crop = cv2.resize(face_crop, (100, 100))

            skip += 1

            if skip % 10 == 0:
                faces_list.append(face_crop)
                print(f"Captured: {len(faces_list)}/200")

            cv2.rectangle(display, (x, y), (x + w, y + h), (0, 255, 0), 2)

        cv2.imshow("Face Scan", display)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if len(faces_list) >= 200:
            break

    cap.release()
    cv2.destroyAllWindows()

    if len(faces_list) == 0:
        print("No face captured")
        return

    data = np.array(faces_list).reshape(len(faces_list), -1)

    save_path = os.path.join(dataset_path, f"{file_name}.npy")
    np.save(save_path, data)

    print(f"Saved: {save_path}")