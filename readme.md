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
실험 환경은 처음 위치에서 테크노 빌딩까지 이동하는 경로로 설정하였고 이동 시간과 거리를 측정하였다.
각 조건마다 5번씩 테스트를 수행하였다.

| Planner | Controller | 평균 시간 | 평균 이동 거리 | 비고 |
| --- | - | ---        | ---      |     -  | - | - |
| Smac planner 2D | DWB | 37.52 | 1.97 | |
| Navfn | DWB | 33.689 | 1.96 | |
| Smac planner 2D | RPP | 32.999 | 1.99 | 경로 추종 실패 사례 발견 |
| Navfn | RPP | 28.463 | 1.94 | |
| Smac planner 2D | MPPI | | | 진행률 88% 근처에서 모두 실패 |
| Navfn | MPPI | 33.300 | 1.94 | |

로봇의 최대 선속도, 각속도를 조절하며 실험을 진행하였고 고속 환경에서 로봇이 controller의 명령을 잘 따르지 않아 목적지 도달에 실패하는 현상을 식별하였다.

# 이후 계획
1. 속도를 높여가며 경로 추종에 실패하는 이유를 알아내기