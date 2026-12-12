# make        build paper.pdf in this folder
# make clean  remove build files (keeps the .tex)
TEX = paper
all:
	latexmk -pdf -interaction=nonstopmode $(TEX).tex
clean:
	latexmk -C $(TEX).tex
