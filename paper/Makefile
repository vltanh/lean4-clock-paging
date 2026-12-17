.PHONY: all pdf figures check audit
all: pdf
BUILD := .build
TEXFLAGS := -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=$(BUILD)
CXX ?= g++
TRACES ?= ../practice/decoded

$(BUILD):
	mkdir -p $@

pdf: | $(BUILD)
	pdflatex $(TEXFLAGS) clock-paging.tex
	pdflatex $(TEXFLAGS) clock-paging.tex
	pdflatex $(TEXFLAGS) clock-paging.tex
	! grep -E 'Warning:|Overfull|Missing character' $(BUILD)/clock-paging.log
	cp $(BUILD)/clock-paging.pdf clock-paging.pdf

figures:
	python3 -B figures.py

check:
	python3 -B verify.py
	python3 -B summary_check.py

audit: | $(BUILD)
	$(CXX) -std=c++17 -O3 -Wall -Wextra trace_audit.cpp -o $(BUILD)/audit
	$(BUILD)/audit "$(TRACES)" > $(BUILD)/decisions.csv
	cmp evidence/decisions.csv $(BUILD)/decisions.csv
