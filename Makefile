.PHONY: setup app test verify status demo
setup:
	python -m pip install -r requirements.txt
app:
	python -m streamlit run app/Home.py
test:
	python -m pytest -q
verify:
	powershell -ExecutionPolicy Bypass -File scripts/verify_bigdata.ps1
status:
	git status --short
demo:
	$$env:FINSCOPE_DATA_MODE="demo"; python -m streamlit run app/Home.py
