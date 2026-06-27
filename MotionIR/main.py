import cv2
from art import text2art

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

banner = f"""
{text2art("Motion IR", font="block")}

You can pick between using your webcam or supplying a video as a source. The program will then detect motion in the frames and create a bounding box around the area of motion.
"""

options = {
    "Use a webcam": 0,
    "Use a video": 1,
}

appRoot = tk.Tk()

# The application title
appRoot.title("Motion IR")

# The application window size
appRoot.geometry("800x600")


def main(user_intent: str, video_path: str = None):
    capture = cv2.VideoCapture(0 if user_intent == 0 else video_path)
    foreground_background = cv2.createBackgroundSubtractorMOG2(
        detectShadows=False, varThreshold=20, history=1000
    )

    while True:
        hasFrame, frame = capture.read()
        if not hasFrame:
            print("No more frames to read, exiting ...")
            break

        # Convert the frame to greyscale
        greyscale = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Apply the background subtractor to the greyscale frame to get the foreground mask
        foreground_mask = foreground_background.apply(greyscale)

        cv2.imshow("Foreground Mask", foreground_mask)

        contours, _ = cv2.findContours(
            foreground_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for contour in contours:
            if cv2.contourArea(contour) > 5000:
                (x, y, w, h) = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 1)

        cv2.imshow("Motion IR", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    capture.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":

    def on_pick_file():
        file_path = filedialog.askopenfilename(
            title="Pick a video", filetypes=[("Video files", "*.mp4")]
        )

        return file_path if file_path else None

    def on_user_intent_picked(event):
        user_intent = options.get(user_intent_combobox.get())

        match user_intent:
            case 0:
                print("Opening the webcam ...")
                main(user_intent)
            case 1:
                video_path = on_pick_file()
                main(user_intent, video_path) if video_path else print(
                    "Operation cancelled"
                )

    print(banner)

    user_intent_combobox = ttk.Combobox(
        appRoot, values=list(options.keys()), state="readonly", width=40
    )
    user_intent_combobox.set("What do you want to do?")
    user_intent_combobox.pack(pady=10)

    user_intent_combobox.bind("<<ComboboxSelected>>", on_user_intent_picked)

    appRoot.mainloop()
