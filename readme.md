# 개요
### 본 워크스페이스의 목적
> 최종적으로는 커스텀 데이터 인터페이스를 사용해서 로봇을 지정된 위치로 이동시켜야 한다.
>
> 본 워크스페이스는 nav2 프레임워크를 사용하여 로봇을 이동시키고 커스텀 데이터 인터페이스와 연동을 테스트하기 위해 생성되었다.

### 환경 설정
- ROS2(iron)
- nav2
- Groot2
- rviz2

### 환경 세팅 방법

1. Nav2 설치
``` 
sudo apt update
sudo apt install ros-{$ROS_DISTRO}-navigation2 ros-{$ROS_DISTRO}-nav2-bringup
```

2. 시각화를 위해서는 Groot2를 설치해야 한다.
- 먼저 `/opt/ros/iron/share/nav2_behavior_tree/nav2_tree_nodes.xml`을 불러와야 bt의 노드들의 정보를 가져올 수 있다.
- 위의 트리를 불러온 다음 커스텀 트리를 불러오면 된다.

# 임시 작성 공간

### 통신 데이터 인터페이스
Nav2에서 액션 서버는 `NavigateToPose` action을 통해 최상위 BT 네비게이터와 통신한다.

### Nav2의 액션 서버들
**Planner**

**Controller**

**Smoother**

**Recovery Server**

### 제공되어야 하는 변환
Navigation 프로젝트는 커뮤니티 표준에 따라 2가지 주요 변환이 제공되어야 한다.
- `map`->`odom`
    - localization, mapping, SLAM 등에 의해 제공된다.
- `odom`->`base_link`
    - odometry 시스템에 의해 제공된다.

REP105에서는 navigation과 더 큰 ROS 생태계에 필요한 frame과 규약을 정의한다. 이러한 규약은 커뮤니티에서 제공되는 풍부한 positioning(localization), odometry 및 SLAM 프로젝트를 사용하기 위해 항상 따라야 한다.

간단하게 설명하면 로봇에 대해 최소한 `map`->`odom`->`base_link`->`[sensor_frames]`를 포함하는 TF 트리를 구성해야 한다는 것이다.

### launch 파일에서 log_level 값
- debug: 상세한 디버깅 정보
- info: 일반적인 실행 정보
- warn: 경고
- error: 오류
- fatal: 치명적인 오류