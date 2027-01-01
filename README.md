<div>
<img src="images/caccht-logo.png" alt="CACCHT logo" height="200">
</div>

[![SWH](https://archive.softwareheritage.org/badge/origin/https://github.com/ETCBC/dss/)](https://archive.softwareheritage.org/browse/origin/https://github.com/ETCBC/dss/)
[![DOI](https://zenodo.org/badge/168822533.svg)](https://zenodo.org/badge/latestdoi/168822533)
[![Project Status: Active – The project has reached a stable, usable state and is being actively developed.](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

# The CACCHT Dead Sea Scrolls dataset

This repo contains transcriptions of biblical and non-biblical Dead Sea Scrolls with linguistic annotations.

See also
[about](docs/about.md)
and
[feature documentation](docs/feature_documentation.md).

You can run your own programs off-line, and publish your work in online notebooks.

### The CACCHT project: Creating Annotated Corpora of Classical Hebrew Texts

This dataset is developed as part of the [CACCHT project](https://caccht.github.io), which is a collaboration of Martijn Naaijer, Christian Canu Højgaard, Martin Ehrensvärd, Robert Rezetko, Oliver Glanz, and Willem van Peursen. The goal of CACCHT is to prepare and publish ancient Semitic texts digitally, that can be used for research and education.

### Software

The main processing tool is [Text-Fabric](https://github.com/annotation/text-fabric/).
It is instrumental to turn the analysis of ancient data into computing narratives.

The ecosystem is Python and Jupyter notebooks.

### Getting started

Install Text-Fabric:

``` sh
pip install "text-fabric[all]"
```

Load the latest release of the dataset in a Jupyter notebook. The data is downloaded the first time you do this:

``` python
from tf.app import use
A = use("ETCBC/dss", hoist=globals())
```

For example, find the verbs in the Community Rule (1QS) and show the first ten:

``` python
results = A.search('''
scroll scroll=1QS
  word sp=verb
''')
A.table(results, end=10)
```

Continue with the
[tutorial](https://nbviewer.jupyter.org/github/etcbc/dss/blob/master/tutorial/start.ipynb).

### Publication

The dataset is described in:

* Martijn Naaijer and Thijs Amersfoort,
  "[A Text-Fabric Dataset of the Dead Sea Scrolls](https://tidsskrift.dk/hiphilnovum/article/view/171089)",
  *HIPHIL Novum* 11/3 (2026).
  DOI: [10.7146/hn.171089](https://doi.org/10.7146/hn.171089)

### Authors

*   [Jarod Jacobs](https://warnerpacific.academia.edu/JarodJacobs)
    at 
    [Warner Pacific College](http://www.warnerpacific.edu)
*   [Martijn Naaijer](https://vu-nl.academia.edu/MartijnNaaijer)
    at 
    [Eep Talstra Center for Bible and Computer](http://etcbc.nl)
*   [Dirk Roorda](https://github.com/dirkroorda) at
    [DANS](https://www.dans.knaw.nl)

### Acknowledgements

* [Martin Abegg](https://en.wikipedia.org/wiki/Martin_Abegg)
  for providing his data files to us;
* Thijs Amersfoort (11Q19, 1Qisaa, 1Q8, 4Q55, 4Q56, 4Q57, 4Q58, 4Q59, 4Q60, 4Q61, 4Q62, 4Q62a, 4Q63, 4Q64, 4Q65, 4Q66, 4Q67, 4Q68, 4Q69, 4Q69a, 4Q69b, 5Q3, Mur3) and Saulo de Oliveira Cantanhêde (1QpHab, 1QSa)
  for correcting the morphological parsing of these scrolls;
* the encoders of the ETCBC [extrabiblical](https://github.com/ETCBC/extrabiblical) dataset
  (Constantijn Sikkel and others) for the parsing of 1QS, 1QM and 1QHa;

**N.B.:** Releases of this repo have been archived at
the
[Software Heritage Archive](https://www.softwareheritage.org)
and
[Zenodo](https://zenodo.org).
Click the badges to be taken to the archives. There you find ways to cite this work.

## License

This dataset is licensed under a [Creative Commons Attribution-NonCommercial 4.0 International License (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).
