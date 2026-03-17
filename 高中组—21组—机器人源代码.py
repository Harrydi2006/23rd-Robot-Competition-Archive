#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import numpy as np
import cv2
import base64
import time
from picamera import PiCamera
from picamera.array import PiRGBArray
from functools import partial
import RestfulAPI
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from pprint import pprint
import multiprocessing as mp
import numpy

from PIL import Image

# Yanshee摄像头设置
camera = PiCamera()
camera.resolution = (640, 480)
camera.framerate = 32  # 或者为40
rawCapture = PiRGBArray(camera, size=(640, 480))

# 色域范围
# 设置红色的阈值
lower_red = np.array([160, 40, 40])
upper_red = np.array([179, 255, 255])
# 设置绿色的阈值
lower_green = np.array([30, 100, 100])
upper_green = np.array([80, 255, 255])
# 设置蓝色的阈值
lower_blue = np.array([100, 100, 100])
upper_blue = np.array([124, 255, 255])
# 设置黄色的阈值
lower_yellow = np.array([20, 30, 30])
upper_yellow = np.array([70, 255, 255])
# 设置紫色的阈值
lower_purple = np.array([125, 50, 50])
upper_purple = np.array([150, 255, 255])


# HSV颜色空间转换
def get_circles(img):
    x = 0
    y = 0
    z = 0
    # 图形基本转换
    blurred = cv2.GaussianBlur(img, (11, 11), 0)  # 高斯模糊
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)  # 转换 hsv
    mask = cv2.inRange(hsv, lower_blue, upper_blue)  # 生成掩膜

    # 形态学操作
    mask = cv2.erode(mask, None, iterations=2)
    mask = cv2.dilate(mask, None, iterations=2)
    cnts = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL,
                            cv2.CHAIN_APPROX_SIMPLE)[-2]  # 检测颜色的轮廓
    # 侦测到目标颜色
    if len(cnts) > 0:
        c = max(cnts, key=cv2.contourArea)
        ((x, y), z) = cv2.minEnclosingCircle(c)
    return int(x), int(y), int(z), img


# 读取图片
def getimage(imagename):
    with open(imagename, 'rb') as f:
        img_byte = base64.b64encode(f.read())
    img_str = img_byte.decode('ascii')
    return img_str


def BGR_to_RGB(cvimg):
    pilimg = cvimg.copy()
    pilimg[:, :, 0] = cvimg[:, :, 2]
    pilimg[:, :, 2] = cvimg[:, :, 0]
    return pilimg


animal = 0


def animals_risk_cp(animal_rsk):
    if (animal_rsk == 1):
        RestfulAPI.put_motions(name="jd_slow")
        RestfulAPI.put_voice_tts("请注意减速慢行", interrupt=False)
    elif (animal_rsk == 3):
        RestfulAPI.put_motions(name="traffic_st")
        RestfulAPI.put_voice_tts("请提前停车，避免惊吓到鹿群", interrupt=False)
    elif (animal_rsk == 4):
        RestfulAPI.put_motions(name="jd_stopas")
        RestfulAPI.put_voice_tts("请靠边停车，关闭车灯，不要随意下车", interrupt=False)
    elif (animal_rsk == 5):
        RestfulAPI.put_motions(name="jd_stopas")
        RestfulAPI.put_voice_tts("请靠边停车，禁止鸣笛，不要随意下车", interrupt=False)
    time.sleep(5)
    RestfulAPI.put_motions(name="jdwangxiak")

    return 0;


ip_addr = "127.0.0.1"  # 调用本地服务
RestfulAPI.RobotInit(ip_addr)

url = "http://172.25.16.221:8090//detect"
url_back = "http://172.25.16.221:8090//"
modelId = "696b9b4b5de63d60111a370e9bba8611"  # 模型id
headers = {"Content-Type": "multipart/form-data"}  # 请求头

anglel = 90

angler = 90
exist_left = 2
exist_right = 2
list_angle = [anglel, angler]
list_exists = [exist_left, exist_right]
animals_risk = 0
exist_count = 0
f_confirm=0
A_exist = False
B_exist = False
C_exist = False
D_exist = False
fire_exist = False


if __name__ == '__main__':
    print("version=07211732")
    fire_count = 0
    RestfulAPI.put_devices_volume(100)  # 音量调节
    while True:
        time.sleep(1)
        res = RestfulAPI.do_voice_iat_once()  # 语音识别，iat模式（听写操作）
        words = res["data"]["text"]['ws']  # 获取识别结果
        result = ""
        for word in words:
            result += word['cw'][0]['w'].encode('utf-8')  # 对获取结果进行编码串联
        print(result)
        # "开始工作" in result:
        if result == "开始监测":
            RestfulAPI.put_voice_tts("收到指令！", interrupt=False)
            # 侦测1、3号区域时身体姿态
            RestfulAPI.put_motions(name="jdwangxiak")
            # 让摄像头进行热身

            loopcap = 0
            num = 1
            hm_count = 0

            for capture in camera.capture_continuous(rawCapture,
                                                     format="bgr",
                                                     use_video_port=True):
                human_count = 0
                # 头部旋转角度
                # time.sleep(4)
                now_angle = 90

                RestfulAPI.put_servos_angles({"NeckLR": now_angle}, 200)  # 设置头部旋转角度
                time.sleep(1)
                time.sleep(3)
                frame = capture.array  # 获取图像
                cv2.imshow('1', frame)
                plt_img = BGR_to_RGB(frame)
                plt.imshow(plt_img)
                plt.show()
                # 显示frame图像
                # 在准备下一帧时清除流
                rawCapture.truncate(0)
                time.sleep(0.2)
                if cv2.waitKey(2) & 0xFF == ord('q'):  # 每帧数据延时 1ms，延时不能为 0，否则读取的结果会是静态帧
                    break
                # 确定裁剪区域
                # x = crop_x[num - 1]
                # y = crop_y[num - 1]
                # w = crop_w[num - 1]
                # #h = crop_h[num - 1]
                img_crop = frame
                # [(y ):(y + h ), (x ):(x + w ), ]  # 裁剪坐标为[y0:y1, x0:x1]
                if now_angle == anglel:
                    cv2.imwrite("./mk1.jpg", img_crop)
                    img_str = ("./mk1.jpg")
                # elif now_angle == angler:
                #     cv2.imwrite("./mk3.jpg", img_crop)
                #     img_str = ("./mk3.jpg")

                print(now_angle)
                # 存储裁剪完成的图片
                # else:
                #     cv2.imwrite("./mk.jpg", img_crop)
                #     img_str = ("./mk.jpg")
                time.sleep(0.5)
                # 打包发送
                img_data = {'file': open(img_str, 'rb')}
                cv2.imshow('img', frame)  # 拼接JSON字符串
                # json_mod = json.dumps(img_data)
                # print(now_angle)
                res = requests.post(url, files=img_data, verify=False)
                # .text
                # result_img=requests.get()
                res_json = json.loads(res.text)
                # json_plain = json.loads(res)
                print(res_json)


                # time.sleep(0.1)
                # 确认裁剪区域有无目标
                # 加入识别可信度score判断,score值越大，可信度越高
                f_count = 0

                if res_json['status'] == 2:
                    if (fire_exist == False):
                        print("未检测到任何目标")
                    elif (fire_exist == True and fire_count > 2):
                        print("火已被扑灭，全员撤离，受损严重区域有")
                        if(A_exist==True):
                            print("A区")
                        if(B_exist==True):
                            print("B区")
                        if(C_exist==True):
                            print("C区")
                        if(D_exist==True):
                            print("D区")
                        fire_count = 0
                        A_exist = False
                        B_exist = False
                        C_exist = False
                        D_exist = False
                    else:
                        fire_count += 1
                elif res_json['status'] == 1:
                    fire_count = 0
                    print("res_json['result_url']:" + res_json['result_url'])
                    str0 = eval(repr(res_json['result_url']).replace('\\\\', '\\'))
                    # result_img = str(url_back) + str(eval(json.dumps(str0)))
                    # result_img = "http://172.25.16.221:8090/" + res_json['result_url']
                    # print('/n' + result_img)
                    # img = requests.get(str(result_img))
                    # # #r = Image.open(img)
                    # #
                    # img.raise_for_status()
                    #
                    # with open("./result.jpg", 'wb') as f:
                    #     f.write(img.content)
                    #     f.close()
                    #     print("保存成功")
                    # image_r = numpy.array("./result.jpg")
                    # # imgw=img.raise_for_status()
                    # # 写入图片
                    # # with open("py017.jpeg", "wb") as f:
                    # #     f.write(r.content)
                    # # print(img1)
                    # # #cv2.imshow('img', img1)
                    # # #img1 = cv2.imdecode(img_result, cv2.COLOR_RGB2BGR)
                    # #
                    # r_i = mpimg.imread('./result.jpg')
                    # # cv2.imshow('result', image_r)
                    # plt.imshow(r_i)
                    # plt.show()
                    result_names = list(res_json['img_info'].keys())
                    result_count = len(res_json['img_info'])


                    for i in range(result_count):

                        xmax = str(res_json['img_info'][result_names[i]]['xmax'])
                        xmin = str(res_json['img_info'][result_names[i]]['xmin'])
                        ymax = str(res_json['img_info'][result_names[i]]['ymax'])
                        ymin = str(res_json['img_info'][result_names[i]]['ymin'])

                        print(str(fire_exist))
                        if (str(result_names[i])[:-3])=="fire" and fire_exist==False:
                            f_count += 1
                            print("发现起火,在")
                            RestfulAPI.put_voice_tts("发现起火,在", interrupt=False)

                            print("进入A")
                            xmax = str(res_json['img_info'][result_names[i]]['xmax'])
                            xmin = str(res_json['img_info'][result_names[i]]['xmin'])
                            ymax = str(res_json['img_info'][result_names[i]]['ymax'])
                            ymin = str(res_json['img_info'][result_names[i]]['ymin'])
                            print("xmax="+xmax+"xmin="+xmin+"ymax="+ymax+"ymin"+ymin)
                            if (int(xmax) <= 320 and int(ymin) <= 168):

                                print("1区")
                                RestfulAPI.put_voice_tts("1区", interrupt=False)
                                A_exist=True
                            if (int(xmax) > 320 and int(ymin) <=168):
                                print("2区")
                                RestfulAPI.put_voice_tts("2区", interrupt=False)
                                B_exist=True
                            if (int(xmax) <= 320  and int(ymin) > 168):
                                print("3区")
                                RestfulAPI.put_voice_tts("3区", interrupt=False)
                                C_exist=True
                            if (int(xmax) > 320 and int(ymin) > 168):
                                print("4区")
                                RestfulAPI.put_voice_tts("4区", interrupt=False)
                                D_exist=True
                            # print("起火")
                            fire_exist = True



                        if (str(result_names[i])[:-3]) == "human":
                            print("进入B")
                            human_count+=1
                        if (str(result_names[i])[:-3])=="fire" and fire_exist==True:
                            print("进入C")
                            xmax = str(res_json['img_info'][result_names[i]]['xmax'])
                            xmin = str(res_json['img_info'][result_names[i]]['xmin'])
                            ymax = str(res_json['img_info'][result_names[i]]['ymax'])
                            ymin = str(res_json['img_info'][result_names[i]]['ymin'])

                            f_count += 1
                            if (int(xmax) <= 320 and int(ymin) <= 168):
                                print("A")
                                if(A_exist==False):
                                    print("火焰蔓延至1区")
                                    RestfulAPI.put_voice_tts("火焰蔓延至1区", interrupt=False)
                                    A_exist=True
                            if (int(xmax) > 320 and int(ymin) <= 168):
                                print("B")
                                if(B_exist==False):
                                    print("火焰蔓延至2区")
                                    RestfulAPI.put_voice_tts("火焰蔓延至2区", interrupt=False)
                                    B_exist=True
                            if (int(xmax) <= 320 and int(ymin) > 168):
                                print("C")
                                if(C_exist==False):
                                    print("火焰蔓延至3区")
                                    RestfulAPI.put_voice_tts("火焰蔓延至3区", interrupt=False)
                                    C_exist=True
                            if (int(xmax) > 320 and int(ymin) > 168):
                                print("D")
                                if(D_exist==False):
                                    print("火焰蔓延至4区")
                                    RestfulAPI.put_voice_tts("火焰蔓延至4区", interrupt=False)
                                    D_exist=True

                        if (str(result_names[i])[:-3]) == "fire":
                            f_count+=1
                            print(f_count)
                            print("进入D")
                    if(fire_exist==True and human_count!=0):
                        print("进入E")
                        print("请所有人尽快疏散,还有"+str(human_count)+"人未撤离")
                        RestfulAPI.put_voice_tts("请所有人尽快疏散,还有"+str(human_count)+"人未撤离", interrupt=False)

                    elif(fire_exist==True and human_count==0 and hm_count==2):
                        print("进入F")
                        print("火未被扑灭，所有人已撤离")
                        RestfulAPI.put_voice_tts("火未被扑灭，所有人已撤离", interrupt=False)
                    elif(fire_exist==True and human_count==0 and hm_count!=2):
                        print("进入G")
                        hm_count+=1
                        print("hm_count="+str(hm_count))
                    if(f_count==0 and f_confirm==1):
                        print("进入H")
                        print("火焰已被熄灭"+"仍有"+str(human_count)+"未撤离，可能需要进行抢救,受损严重区域")
                        RestfulAPI.put_voice_tts("火焰已被熄灭"+"仍有"+str(human_count)+"未撤离，可能需要进行抢救,受损严重区域", interrupt=False)
                        if(A_exist==True):
                            print("A区")
                        if(B_exist==True):
                            print("B区")
                        if(C_exist==True):
                            print("C区")
                        if(D_exist==True):
                            print("D区")

                    elif(f_count==0 and f_confirm<2):
                        f_confirm+=1
                        print("进入I")
                    # elif():
                    #     print("进入J")
                    #     f_confirm=0
                    print("A="+str(A_exist)+"B="+str(B_exist)+"C="+str(C_exist)+"D="+str(D_exist))
                    # if (result_count > 1):
                    #     print("检测到起火，共" + result_count + "处，分别为")
                    #     for i in range(result_count):
                    #         xmax = str(res_json['img_info'][result_names[i]]['xmax'])
                    #         xmin = str(res_json['img_info'][result_names[i]]['xmin'])
                    #         ymax = str(res_json['img_info'][result_names[i]]['ymax'])
                    #         ymin = str(res_json['img_info'][result_names[i]]['ymin'])
                    #         if (xmax <= "320" and ymin < "175"):
                    #
                    #             print("A区")
                    #         elif (xmax > "320" and ymin < "175"):
                    #             print("B区")
                    #         elif (xmax <= "320" and ymin > "175"):
                    #             print("C区")
                    #         elif (xmax > "320" and ymin > "175"):
                    #             print("D区")
                    #     print("请特殊人群撤离，其余人员原地待命")
                    # else:
                    #     print("发现一处起火")
                    #     xmax = str(res_json['img_info'][result_names[0]]['xmax'])
                    #     xmin = str(res_json['img_info'][result_names[0]]['xmin'])
                    #     ymax = str(res_json['img_info'][result_names[0]]['ymax'])
                    #     ymin = str(res_json['img_info'][result_names[0]]['ymin'])
                    #     if (xmax <= "320" and ymin < "175"):
                    #         print("A区起火")
                    #     elif (xmax > "320" and ymin < "175"):
                    #         print("B区起火")
                    #     elif (xmax <= "320" and ymin > "175"):
                    #         print("C区起火")
                    #     elif (xmax > "320" and ymin > "175"):
                    #         print("D区起火")
                    # time.sleep(10)
                    # frame = capture.array  # 获取图像
                    # cv2.imshow('1', frame)
                    # plt_img = BGR_to_RGB(frame)
                    # plt.imshow(plt_img)
                    # plt.show()
                    # # 显示frame图像
                    # # 在准备下一帧时清除流
                    # rawCapture.truncate(0)
                    # time.sleep(0.2)
                    # if cv2.waitKey(2) & 0xFF == ord('q'):  # 每帧数据延时 1ms，延时不能为 0，否则读取的结果会是静态帧
                    #     break
                    # # 确定裁剪区域
                    # # x = crop_x[num - 1]
                    # # y = crop_y[num - 1]
                    # # w = crop_w[num - 1]
                    # # #h = crop_h[num - 1]
                    # img_crop = frame
                    # # [(y ):(y + h ), (x ):(x + w ), ]  # 裁剪坐标为[y0:y1, x0:x1]
                    # if now_angle == anglel:
                    #     cv2.imwrite("./mk1.jpg", img_crop)
                    #     img_str = ("./mk1.jpg")
                    # elif now_angle == angler:
                    #     cv2.imwrite("./mk3.jpg", img_crop)
                    #     img_str = ("./mk3.jpg")
                    #
                    # print(now_angle)
                    # time.sleep(0.5)
                    # # 打包发送
                    # img_data = {'file': open(img_str, 'rb')}
                    # cv2.imshow('img', frame)  # 拼接JSON字符串
                    #
                    # res = requests.post(url, files=img_data, verify=False)
                    # res_json = json.loads(res.text)
                    #
                    # print(res_json)
                    # result_names = list(res_json['img_info'].keys())
                    # result_count = len(res_json['img_info'])
                    #
                    # if (result_count == 0):
                    #     print("火已被扑灭，请等待相关人员示意")
                    # else:
                    #     print("火未被扑灭，请全员疏散")
                    #     fire_exist = True
                    #     continue
                else:
                    print("status conde error")
        elif result == "停止监测":
            break
camera.close()
cv2.destroyAllWindows()
