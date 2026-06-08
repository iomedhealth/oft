# OMOP Federated Token (OFT)

[![PyPI version](https://badge.fury.io/py/spindle-token.svg)](https://badge.fury.io/py/spindle-token)

The open source implementation of the Open Privacy Preserving Record Linkage (OPPRL) protocol, specifically built for the **OMOP Common Data Model (CDM)**. OFT enables secure, privacy-preserving patient linkage across federated data networks like **OHDSI**, **EHDEN**, and **DARWIN EU**.

## Rationale

Privacy Preserving Record Linkage (PPRL) is a crucial component of data de-identification systems, particularly in federated healthcare networks. PPRL obfuscates identifying attributes or other sensitive information about the subjects described in the records of a dataset while still preserving the ability to link records pertaining to the same subject through the use of an encrypted token. This practice is sometimes referred to as "tokenization" and is an essential component of data de-identification when mapping observational health data to the OMOP CDM.

The task of PPRL is to replace the attributes of every record denoting Personally Identifiable Information (PII) with a token produced by a one-way cryptographic function. This prevents observers of the tokenized OMOP datasets from obtaining the PII. The tokens are produced deterministically such that input records with the same, or similar, PII attributes will produce an identical token. This allows researchers and practitioners in networks like **OHDSI**, **EHDEN**, and **DARWIN EU** to associate records across different clinical sites and databases that belong to the same patient, without ever having access to the underlying PII.

Tokenization is also used when data is shared between organizations to limit, or in some cases fully mitigate, the risk of subject re-identification. Each party produces encrypted tokens using a different secret key ("Project Salt") so that any compromised data asset is, at worst, only matchable to other datasets maintained by the same party. During data sharing transactions, a specific "transcode" data flow is used to re-encrypt the sender's tokens into ephemeral tokens that do not match tokens in any other dataset and can only be ingested using the recipient's secret key. At no point in the "transcode" data flow is the original PII used.

OMOP Federated Token (OFT) is the canonical implementation of the [Open Privacy Preserving Record Linkage](https://token.spindlehealth.com/opprl/PROTOCOL/) (OPPRL) protocol adapted for OMOP. This protocol presents a standardized methodology for tokenization that can be implemented in any OMOP ETL pipeline to increase network interoperability. OFT is a Python library that supports multiple backends (**PySpark**, **Pandas**, and **Polars**) to efficiently run tokenization workloads of any scale, from local lightweight ETLs using `dbt-python` to massive distributed cluster processing.

The pre-v1.0 versions of this library were published under the name "carduus" and the deprecated APIs can be found [here](https://token.spindlehealth.com/carduus/api/).

## Getting Started

See the [getting started guide](https://token.spindlehealth.com/guides/getting-started/) on the project's web page for a detailed explanation of how OFT is used, including example code snippets.

The full [API](https://token.spindlehealth.com/api/) and an [example usage on Databricks](https://token.spindlehealth.com/guides/databricks/) are also provided on the project's web page.

## Migrating from OPPRL V1 to V2

New integrations should use `OpprlV2`. The current examples in this repository use V2 unless they are explicitly historical.

If you already have code that imports `OpprlV1`, the migration path is usually a small mechanical change:

1. Replace `OpprlV1` imports with `OpprlV2`.
2. Keep the same attribute mapping and token selection.
3. Re-run your tokenization and transcode tests against your existing data.

`OpprlV2` preserves the V1 token structure and normalization rules, but it canonicalizes the private key before deriving the AES key. That means V2 is the right choice when you want the same logical protocol behavior with stable results across equivalent PEM encodings of the same RSA key.

If you need byte-for-byte compatibility with historical V1 token outputs, keep using `OpprlV1` for those flows.

## Independent Security Review

An independent, leading cybersecurity firm, [Echelon Risk + Cyber](https://echeloncyber.com/), was engaged to conduct an audit of the token implementation. The review evaluated and confirmed alignment with industry best practices in secure software development, cryptographic algorithm selection, and tokenization methods.

[View the full report](https://echeloncyber.com/spindle-health-security-certification-report).

This report reflects Echelon Risk + Cyber’s independent professional opinion as of the date of review and does not constitute a warranty, certification, or guarantee of future performance or security. The scope of the assessment was limited to the artifacts, documentation, and workshop discussions reviewed through May 30, 2025, and does not extend to undisclosed code, subsequent modifications, or third-party dependencies.

## Contributing

Please refer to the [contributing guide](https://token.spindlehealth.com/CONTRIBUTING/) for information on how to get started contributing to the project.

### Organizations that have contributed

<a href="https://spindlehealth.com/">
    <img
        src="assets/spindle_health.png"
        alt="Spindle Health"
        style="height: 3rem"
    />
</a>
<br/>
<a href="https://echeloncyber.com/">
    <img
        src="assets/echelon_risk_cyber.png"
        alt="Echelon Risk + Cyber"
        style="height: 3rem"
    />
</a>
<br/>
<a href="https://iomed.health/">
    <strong>IOMED</strong>
</a>

### Individuals that have contributed

* [Julie Ferris](https://github.com/queenofclaims) - @queenofclains
* [Rich Ferris](https://github.com/rtferris) - @rtferris
* [Erik Dreyer](https://github.com/edreyer) - @edreyer
* [Eddie Pantridge](https://github.com/erp12) - @erp12
