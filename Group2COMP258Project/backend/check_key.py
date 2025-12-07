import os
from dotenv import load_dotenv

# 1. .env 파일 로드 시도
loaded = load_dotenv()

print(f"1. .env file loaded? : {loaded}") # True가 나와야 함

# 2. 키 값 읽어보기
key = os.getenv("GEMINI_API_KEY")

if key:
    print(f"2. API Key found! Starts with: {key[:5]}...")
    print("✅ 설정 성공! 이제 app.py를 실행하세요.")
else:
    print("❌ API Key is None. (키를 못 찾음)")
    print("   -> .env 파일 안에 'GEMINI_API_KEY=...' 라고 적혀있는지 확인하세요.")