from moviepy import VideoFileClip, concatenate_videoclips, vfx
import cv2
import numpy as np
import matplotlib.pyplot as plt

def is_day_frame(frame, brightness_threshold=50):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    avg_brightness = np.mean(gray)
    return avg_brightness > brightness_threshold

def get_day_segments(video_path, check_interval=1.0, brightness_threshold=50):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps

    day_segments = []
    segment_start = None

    def get_frame_at(time):
        cap.set(cv2.CAP_PROP_POS_MSEC, time * 1000)
        success, frame = cap.read()
        return frame if success else None

    t = 0
    while t < duration:
        frame = get_frame_at(t)
        if frame is None:
            break

        if is_day_frame(frame, brightness_threshold):
            if segment_start is None:
                segment_start = t
        else:
            if segment_start is not None:
                day_segments.append((segment_start, t))
                segment_start = None
        t += check_interval

    if segment_start is not None:
        day_segments.append((segment_start, duration))

    cap.release()
    return day_segments


def extract_and_speed_up(video_path, output_path, speed_factor=2.0, brightness_threshold=50):
    day_segments = get_day_segments(video_path, brightness_threshold=brightness_threshold)
    print(f"day segments: {day_segments}")
    
    clip = VideoFileClip(video_path)
    day_clips = [clip.subclip(start, end) for start, end in day_segments]

    if not day_clips:
        print("No day footage found.")
        return

    final_clip = concatenate_videoclips(day_clips)
    final_clip = final_clip.fx(vfx.speedx, factor=speed_factor)
    final_clip.write_videofile(output_path, codec='libx264')


# Example usage
extract_and_speed_up(
    video_path='03_20190107162815.avi',
    output_path='day_only_fast.mp4',
    speed_factor=2.0,               # Speed up by 2x
    brightness_threshold=50         # Adjust this based on your footage
)
