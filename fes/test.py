from ultralytics import YOLO
import cv2
import numpy as np
import math

# 1. تحميل نموذج YOLO الأكثر دقة
model = YOLO('yolov8s.pt')  # استخدام النسخة الصغيرة (small) لدقة أعلى

def calculate_finger_angles(contour, defects):
    """حساب زوايا الأصابع بدقة"""
    finger_points = []
    for i in range(defects.shape[0]):
        s, e, f, d = defects[i,0]
        start = tuple(contour[s][0])
        end = tuple(contour[e][0])
        far = tuple(contour[f][0])
        
        # حساب أطوال أضلاع المثلث
        a = math.sqrt((end[0]-start[0])**2 + (end[1]-start[1])**2)
        b = math.sqrt((far[0]-start[0])**2 + (far[1]-start[1])**2)
        c = math.sqrt((end[0]-far[0])**2 + (end[1]-far[1])**2)
        
        # حساب الزاوية باستخدام قانون جيب التمام
        angle = math.acos((b**2 + c**2 - a**2)/(2*b*c)) * 180/math.pi
        if angle < 90 and d > 12000:  # معايير معدلة
            finger_points.append(far)
    
    return finger_points

def detect_gesture(hand_roi):
    """دالة محسنة للتعرف على الإيماءات"""
    try:
        # معالجة الصورة
        blurred = cv2.GaussianBlur(hand_roi, (9,9), 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
        
        # نطاق لون الجلد المعدل
        lower_skin = np.array([0, 30, 60], np.uint8)
        upper_skin = np.array([25, 255, 255], np.uint8)
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        # تحسين الرؤية
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7,7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        
        # كشف الخطوط العريضة
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return "NO HAND DETECTED"
        
        max_contour = max(contours, key=cv2.contourArea)
        hull = cv2.convexHull(max_contour, returnPoints=False)
        
        if len(hull) > 3:
            defects = cv2.convexityDefects(max_contour, hull)
            if defects is not None:
                fingers = calculate_finger_angles(max_contour, defects)
                
                # تحليل نسبة الطول/العرض
                aspect_ratio = hand_roi.shape[0]/hand_roi.shape[1]
                
                if len(fingers) == 0 and aspect_ratio > 1.5:
                    return "👍 YES"
                elif len(fingers) >= 2 or aspect_ratio < 0.8:
                    return "👎 NO"
        
        return "UNKNOWN GESTURE"
    
    except Exception as e:
        print(f"Detection Error: {e}")
        return "ERROR"

# إعداد الكاميرا
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# نافذة تحكم في المعايير
cv2.namedWindow('Controls')
cv2.createTrackbar('Confidence', 'Controls', 70, 100, lambda x: None)
cv2.createTrackbar('Defect Depth', 'Controls', 120, 200, lambda x: None)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        continue
    
    frame = cv2.flip(frame, 1)
    
    # قراءة معايير التحكم
    conf = cv2.getTrackbarPos('Confidence', 'Controls')/100
    min_defect = cv2.getTrackbarPos('Defect Depth', 'Controls')*100
    
    # الكشف عن اليدين
    results = model(frame, classes=0, conf=conf, verbose=False)
    
    for result in results:
        for box in result.boxes:
            x1,y1,x2,y2 = map(int, box.xyxy[0])
            
            # اقتصاص منطقة اليد مع هامش ديناميكي
            margin = int((y2-y1)*0.3)
            hand_roi = frame[max(0,y1-margin):min(y2+margin,frame.shape[0]), 
                          max(0,x1-margin):min(x2+margin,frame.shape[1])]
            
            if hand_roi.size == 0:
                continue
                
            # التعرف على الإيماءة
            gesture = detect_gesture(hand_roi)
            
            # عرض النتائج
            color = (0,255,0) if "YES" in gesture else (0,0,255)
            cv2.rectangle(frame, (x1,y1), (x2,y2), color, 3)
            cv2.putText(frame, gesture, (x1,y1-50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.8, color, 4)
    
    cv2.imshow('Gesture Control', frame)
    
    key = cv2.waitKey(1)
    if key == 27:  # زر ESC للخروج
        break
    elif key == ord('r'):  # زر R لإعادة المعايرة
        cv2.setTrackbarPos('Confidence', 'Controls', 70)
        cv2.setTrackbarPos('Defect Depth', 'Controls', 120)

cap.release()
cv2.destroyAllWindows()