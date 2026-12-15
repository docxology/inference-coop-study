# LaTeX preamble

Packages and settings for the rendered PDF. The docxology/template renderer reads
the fenced block below into the combined document's preamble.

```latex
% The template expects theorem environments and listings to be declared here, and
% warns about any that are missing.
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{amsthm}
\newtheorem{theorem}{Theorem}[section]
\newtheorem{remark}[theorem]{Remark}
\newtheorem{example}[theorem]{Example}
\usepackage{listings}
\lstset{basicstyle=\ttfamily\small,breaklines=true,columns=fullflexible}

% Layout
\usepackage{geometry}
\geometry{margin=1in,includefoot}
\usepackage{float}
\usepackage{graphicx}

% Tables
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}

% Typography
\usepackage{microtype}
\usepackage{xcolor}
\definecolor{ledger}{HTML}{1F4E5F}

% Cross-references and citations. Addresses print in the text face and may break
% after a hyphen as well as a slash.
\PassOptionsToPackage{hyphens}{url}
\usepackage{hyperref}
\urlstyle{same}
\hypersetup{
    colorlinks=true,
    allcolors=ledger
}
\usepackage[capitalise,noabbrev]{cleveref}
\usepackage{natbib}
```
