.PHONY: all pdf check
all: pdf
BUILD := .build
TEXFLAGS := -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=$(BUILD)

$(BUILD):
	mkdir -p $@

pdf: | $(BUILD)
	pdflatex $(TEXFLAGS) fifo-clock.tex
	pdflatex $(TEXFLAGS) fifo-clock.tex
	pdflatex $(TEXFLAGS) fifo-clock.tex
	! grep -E 'Warning:|Overfull|Missing character' $(BUILD)/fifo-clock.log
	cp $(BUILD)/fifo-clock.pdf fifo-clock.pdf

check:
	python3 -B verify.py
