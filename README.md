<p align="center">
  <img src="docs/images/cover.jpg" alt="ReTrace: 유출된 사진에서 사본 수령자를 찾은 결과 화면" width="100%">
</p>

<p align="center">
  화면을 찍어 유출한 사진에서 <b>누구에게 준 사본인지</b> 찾고, 원본부터의 배포 경로를 보여주는 문서 추적 서비스
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Java_21-1E4FE0?logo=openjdk&logoColor=white" alt="Java 21">
  <img src="https://img.shields.io/badge/Spring_Boot_4-1E4FE0?logo=springboot&logoColor=white" alt="Spring Boot 4">
  <img src="https://img.shields.io/badge/Python-1E4FE0?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/OpenCV-1E4FE0?logo=opencv&logoColor=white" alt="OpenCV">
  <img src="https://img.shields.io/badge/React-1E4FE0?logo=react&logoColor=white" alt="React">
  <img src="https://img.shields.io/badge/MySQL-1E4FE0?logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Docker-1E4FE0?logo=docker&logoColor=white" alt="Docker">
</p>

> 2026년 10월 해커톤에서 만든 프로토타입입니다.

## 왜 만들었나

기밀 도면은 직원, 협력사, 그다음 협력사로 여러 번 전달됩니다. 유출된 사진이 발견돼도 **누구에게 준 사본에서 나왔는지**는 알기 어렵습니다. 파일 이름이나 메타데이터는 화면을 찍는 순간 사라지기 때문입니다.

ReTrace는 받는 사람마다 다른 워터마크를 이미지 자체에 넣습니다. 그래서 화면을 찍은 사진에서도 사본을 찾을 수 있습니다.

## 동작 방식

```mermaid
flowchart LR
  A["원본 등록"] --> B["받는 사람별<br/>워터마크 사본 발급"]
  B --> C["촬영된 사진 발견"]
  C --> D["사진을 펴고<br/>워터마크 검출"]
  D --> E["사본 식별"]
  E --> F["원본까지<br/>배포 경로 조회"]
```

| 사진 업로드 | 배포 경로 |
|:---:|:---:|
| <img src="docs/images/upload.jpg" alt="기울어진 문서 사진을 올린 화면"> | <img src="docs/images/path.jpg" alt="원본에서 직원 B로 이어지는 배포 경로"> |

## 구조

```mermaid
flowchart LR
  U["브라우저"] --> N["React<br/>nginx :3000"]
  N -->|/api| S["Spring Boot<br/>:8080"]
  S -->|/v1, 내부망| W["워터마크 엔진<br/>Flask, OpenCV"]
  S --> M[("MySQL")]
  S --> F[("파일 저장소")]
```

워터마크 엔진은 숫자 ID만 다루고 이름은 받지 않습니다. 이름과 배포 기록은 백엔드에만 있고, 엔진 포트는 외부에 열지 않습니다.

## 신경 쓴 점

### 1. 화면을 찍어도 남는 워터마크

<img src="docs/images/watermark.jpg" alt="원본, 워터마크를 넣은 사본, 차이, 기울여 찍은 상황 비교" width="100%">

사본 ID를 오류 정정 부호와 함께 이미지의 중주파 대역에 나눠 넣고, 같은 무늬를 타일처럼 반복합니다. 사진에서는 문서를 찾아 원근을 펴고, 모아레를 줄인 뒤 타일의 신호를 합쳐 ID를 찾습니다.

문서마다 신호가 남는 정도가 달라서, 발급할 때 촬영을 미리 시뮬레이션해 **검출 기준을 넘는 가장 약한 강도**를 고릅니다.

| 촬영 시뮬레이션 조건 | 사본 식별 |
|---|---|
| 정면, 15도, 30도, 45도 | 80 / 80 |
| 15도에서 JPEG 품질 60, 40, 20 | 60 / 60 |
| 15도에서 배율 1.0, 0.7 | 40 / 40 |
| 워터마크가 없는 문서 | 오탐 0 / 30 |

<sub>샘플 문서 1종을 후보 12명으로 측정했습니다. 실제 휴대폰 사진이 아닌 시뮬레이션 결과이며, <code>watermark/bench_capture.py</code>로 다시 잴 수 있습니다.</sub>

### 2. 오래 걸리는 분석은 따로 실행한다

분석은 별도 스레드에서 돌고, 화면은 단계별 진행 상태를 확인합니다. 단계를 짧은 트랜잭션으로 나눠 엔진을 기다리는 동안 DB 연결을 잡고 있지 않습니다. 중간에 취소하면 낙관적 락으로 충돌을 감지해 늦게 도착한 결과를 버립니다.

### 3. 밖으로 나간 파일의 경로도 이어진다

보호 파일(`.hck`)에는 이미지 대신 서명된 전달 기록만 들어 있습니다. 받은 사람이 뷰어로 열면 그 사람의 사본이 새로 발급되고 기록에 한 줄이 추가됩니다. 기록은 해시로 이어져 있고 서버가 HMAC으로 서명해서, 내용을 바꾸거나 중간을 지우면 드러납니다.

### 4. 아는 것만 보여준다

등록된 배포 기록만 보여주고, 기록에 없는 이동은 추측하지 않습니다. 결과 화면에도 실제 유출자를 확정하지 않는다고 표시합니다.

## 한계

- 워터마크가 가리키는 것은 사본이며, 그 사본을 받은 사람이 유출했다는 증거는 아닙니다.
- 심한 잘라내기, 흐림, 재촬영에서는 검출되지 않을 수 있습니다.
- 로그인과 권한 기능이 없는 프로토타입입니다.

## 실행하기

Docker가 필요합니다.

```bash
git clone https://github.com/gihyeon23/HACKATHON_ReTrace.git
cd HACKATHON_ReTrace
cp .env.example .env
```

`.env`에서 비어 있는 두 값을 채웁니다.

| 변수 | 값 |
|---|---|
| `WM_KEY` | 워터마크 비밀키. 임의의 긴 문자열. 바꾸면 이전 사본은 검출되지 않습니다 |
| `FILE_ENCRYPTION_KEY` | `openssl rand -base64 32` 결과 |

```bash
docker compose up -d --build
```

http://localhost:3000 에서 **유출 문서 분석 시작 → 데모 이미지로 체험하기**를 누르면 됩니다. 첫 실행은 이미지를 빌드하고 예시 사본을 만드느라 몇 분 걸립니다.

<details>
<summary><b>폴더 구조와 문서</b></summary>

```
backend/     Spring Boot API: 문서, 사본, 분석, 배포 경로
watermark/   워터마크 삽입과 검출 엔진
frontend/    React 화면
tracing/     보호 파일(.hck)을 먼저 시험한 별도 프로토타입
docs/        API 명세와 기획서
```

- [API 명세](docs/API_SPEC.md)
- [워터마크 엔진 API](watermark/API.md)
- [기획서](docs/PROPOSAL.md)

</details>
