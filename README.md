# pipeline

유튜브 영상 한 편을 만들 때 소스 영상, 편집 구간, 업로드 정보를 한곳에 정리하는 CLI입니다. 현재는 로컬 원본에서 지정한 구간을 잘라 MP4를 만들고, 제목과 설명을 함께 내보냅니다.

## 실행

Python 3.9 이상과 H.264 인코더(libx264)가 포함된 FFmpeg가 필요합니다. 직접 촬영했거나 사용할 권한이 있는 영상을 준비합니다.

```sh
mkdir -p sources
cp /path/to/my-video.mp4 sources/sample.mp4
cp video.example.json video.json
```

`video.json`의 `start`와 `end`에 시작과 끝 시점을 초 단위로 적습니다. 예를 들어 `2`와 `12`를 넣으면 2초 지점부터 최대 10초 길이로 자릅니다. `title`과 `description`도 영상에 맞게 바꿉니다.

```sh
python3 pipeline.py video.json --output build/first-video
```

`build/first-video/video.mp4`를 YouTube Studio에서 선택하고, 같은 폴더의 `upload.json`에서 제목과 설명을 가져옵니다. 원본, 개인 작업 설정, 렌더링 결과는 Git에서 제외합니다.

## 다음 기능

- [ ] 사용 권한이 있는 소스 URL과 출처 기록 및 가져오기
- [ ] 여러 컷 연결과 자막 추가
- [ ] YouTube API로 비공개 업로드하고 영상 ID 기록
