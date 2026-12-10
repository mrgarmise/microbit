# AIDA D01 checked download

Download [part 1](archive/AIDA_D01_Digital_Prototype.zip.part-01), [part 2](archive/AIDA_D01_Digital_Prototype.zip.part-02), [part 3](archive/AIDA_D01_Digital_Prototype.zip.part-03), [part 4](archive/AIDA_D01_Digital_Prototype.zip.part-04) and [ZIP.sha256](ZIP.sha256) into the same directory. The same source files, models, manufacturing artifacts and verification evidence are also available directly in the repository.

Join and verify the four byte ranges before extracting the ZIP.

```sh
cat AIDA_D01_Digital_Prototype.zip.part-0[1-4] > AIDA_D01_Digital_Prototype.zip
sha256sum -c ZIP.sha256
unzip AIDA_D01_Digital_Prototype.zip
(cd AIDA && sha256sum -c release/SHA256SUMS.txt)
```

The transfer is split to fit GitHub's blob API. The joined download is a standard ZIP. [Prototype release status](STATUS.md)
