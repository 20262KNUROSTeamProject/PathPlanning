# 개요
### 본 워크스페이스의 목적
> 최종적으로는 커스텀 데이터 인터페이스를 사용해서 로봇을 지정된 위치로 이동시켜야 한다.
>
> 본 워크스페이스는 nav2 프레임워크를 사용하여 로봇을 이동시키고 커스텀 데이터 인터페이스와 연동을 테스트하기 위해 생성되었다.

### 시스템 구성

![시스템 구성도](./data/images/system_structure.png)

### 개발 환경
| 항목 | 버전 |
| --- | --- |
| ROS2 |iron|
|Nav2|1.2.10(iron)|
|slam_toolbox|2.7.4(iron)|
|rviz2|12.4.10(iron)|

### 환경 세팅

1. Nav2 설치
``` 
sudo apt update
sudo apt install -y \
    ros-iron-navigation2 \
    ros-iron-nav2-bringup \
    ros-iron-slam-toolbox \
    ros-iron-rviz2
```

### 지원 기능
|명령어|기능|
|---|---|
|`ros2 launch path_planning localization_launch.py` | 주어진 지도를 기준으로 로봇의 상대적인 위치 추정 |
|`ros2 launch path_planning navigation_launch.py` | 주어진 지도 상에서 경로 탐색 및 로봇 제어|
|`ros2 launch path_planning rviz_launch.py` | rviz2 실행|
|`ros2 launch path_planning slam_launch.py` | SLAM 수행|
|`ros2 run path_planning save_map_client` | SLAM으로 생성된 지도를 pgm과 yaml 파일로 저장 |
|`ros2 run path_planning goal_pose_client` |로봇에 목적지까지 이동 명령|

# 실험 결과
