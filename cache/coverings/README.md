# The La Jolla Coverings Repository

A *(v,k,t)*-*covering design* is a collection of *k*-element subsets,
called blocks, of {*1,2,...,v*}, such that any *t*-element subset is
contained in at least one block.  The covering number *C(v,k,t)* is the minimum
number of blocks needed for a covering design.

For 30 years I maintained a covering designs repository, which evolved from
static HTML pages to an SQL database.  Over the years the database expanded to
contain *(v,k,t)*-covering designs with *v ≤ 100*, *k ≤ 25*, and
*t≤8*.  With a few exceptions, only coverings with at
most 150,000 blocks were kept, to keep the database a reasonable size.  Over
the years more than one hundred people contributed tens of thousands of
improvements. 

In March, 2026, I froze the database, and in August shut down my database.
This repository has all the information that was in the database, in the following files:

- `covers.json`: the best covering designs I had for each *(v,k,t)*.
- `coverdata.json`: data about the covering designs: size, lower bound, and a record of past improvements.
-  `covering_code.py`: python code to read the json files and manipulate the data.
- `covering_designs.ipynb`: a Jupyter notebook, providing a graphical user interface to handle the data and code.

This is an experiment in making a FAIR (Findable, Accessible,
Interoperable, Reusable) mathematical database (see [The FAIR Guiding
Principles for scientific data management and
stewardship](https://doi.org/10.1038/sdata.2016.18) for details.
After researching different approaches used by researchers in
many different scientific areas, implementing it as a Jupyter Notebook
seemed like the best current option.  This and other combinatorial databases,
such as difference sets and circulant weighing matrices, may be found at 
[my github page](https://dmgordo.github.io).

Anyone wishing to use this data to do research on coverings is welcome to under
the [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0) license (giving
attribution to the original work).


## Contact 
If you encounter any problems with this repository, please report them
to <dmgordo@gmail.com>.
