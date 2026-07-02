import cv2
import numpy as np
import os

def recognizeface():
    def distance(v1, v2):
        return np.sqrt(((v1 - v2) ** 2).sum())

    def knn(train, test, k=5):
        dist = []
        for i in range(train.shape[0]):
            ix = train[i, :-1]
            iy = train[i, -1]
            d = distance(test, ix)
            dist.append([d, iy])
        dk = sorted(dist, key=lambda x: x[0])[:k]
        closest_distance = dk[0][0]
        labels = np.array(dk)[:, -1]
        output = np.unique(labels, return_counts=True)
        index = np.argmax(output[1])
        return output[0][index], closest_distance

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_alt.xml")
    dataset_path = "./face_dataset/"

    face_data = []
    labels = []
    class_id = 0
    names = {}

    if not os.path.exists(dataset_path) or len(os.listdir(dataset_path)) == 0:
        print("No face data found.")
        cap.release()
        return None

    for fx in os.listdir(dataset_path):
        if fx.endswith(".npy"):
            names[class_id] = fx[:-4]
            data_item = np.load(os.path.join(dataset_path, fx))
            face_data.append(data_item)
            target = class_id * np.ones((data_item.shape[0],))
            labels.append(target)
            class_id += 1

    face_dataset = np.concatenate(face_data, axis=0)
    face_labels = np.concatenate(labels, axis=0).reshape((-1, 1))
    trainset = np.concatenate((face_dataset, face_labels), axis=1)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)

        for face in faces[:1]:
            x, y, w, h = face
            face_section = frame[y:y+h, x:x+w]
            face_section = cv2.resize(face_section, (100, 100))
            out, min_dist = knn(trainset, face_section.flatten())

            if min_dist < 6000:
                recognized_name = names[int(out)]
                cv2.putText(frame, recognized_name, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cap.release()
                cv2.destroyAllWindows()
                return recognized_name

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    return None

if __name__ == "__main__":
    recognizeface()