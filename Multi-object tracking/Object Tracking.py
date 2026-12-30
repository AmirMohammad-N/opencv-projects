
import cv2
import matplotlib.pyplot as plt

video_input_file_name = "C:/Users/Pc/Desktop/New folder (2)/slow_traffic_small.mp4"
tracker_type = 'CSRT'

if tracker_type == 'CSRT':
    cap = cv2.VideoCapture(video_input_file_name)
    success, frame = cap.read()

    if not success:
        print("Could not read video")
        cap.release()
        raise SystemExit

    bboxes = cv2.selectROIs('MultiTracker', frame)
    cv2.destroyAllWindows()

    frame_draw = frame.copy()
    for box in bboxes:
        p1 = (int(box[0]), int(box[1]))
        p2 = (int(box[0] + box[2]), int(box[1] + box[3]))
        cv2.rectangle(frame_draw, p1, p2, (0, 0, 255), 2, 1)

    plt.imshow(frame_draw[..., ::-1])
    plt.show()

    multiTracker = cv2.legacy.MultiTracker_create()

    for bbox in bboxes:
        tracker = cv2.legacy_TrackerCSRT.create()
        multiTracker.add(tracker, frame, tuple(bbox))

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        success, boxes = multiTracker.update(frame)

        for box in boxes:
            p1 = (int(box[0]), int(box[1]))
            p2 = (int(box[0] + box[2]), int(box[1] + box[3]))
            cv2.rectangle(frame, p1, p2, (0, 0, 255), 2, 1)

        cv2.imshow('MultiTracker', frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cv2.destroyAllWindows()
    cap.release()
