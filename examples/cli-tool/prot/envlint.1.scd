envlint(1)

# NAME

envlint - validate `.env` files for syntax errors, duplicate keys, and schema compliance

# SYNOPSIS

*envlint* [OPTIONS] [FILE...]

# DESCRIPTION

*envlint* reads one or more dotenv files and validates them against syntax rules
and an optional schema file. If no _FILE_ arguments are provided, *envlint* reads
`./.env`. Passing `-` reads from standard input.

Validation diagnostics are written to standard output in the selected format.
Operational errors (unreadable files, invalid flags) are written to standard
error. *envlint* never modifies input files and never executes shell
substitutions.

# OPTIONS

*-f, --format* <text|json>
	Output format for validation results written to standard output. Defaults to
	`text`.

*-s, --schema* <PATH>
	Path to a schema file declaring required keys and value patterns. If omitted,
	only syntax and duplicate-key checks are performed.

*--strict*
	Treat warnings (such as empty values or unsorted keys) as errors.

*-q, --quiet*
	Suppress standard output. Communicate result exclusively via exit status.

*-h, --help*
	Print usage summary to standard output and exit with status 0.

*-V, --version*
	Print version string (`envlint <semver>`) to standard output and exit with
	status 0.

# EXIT STATUS

*0*
	All inspected files passed validation with no errors.

*1*
	One or more validation errors were found (or warnings under *--strict*).

*2*
	Invocation error (unknown flag, invalid format value, missing or unreadable
	file, or malformed schema file).

# ENVIRONMENT

*NO_COLOR*
	When set to any non-empty value, disables ANSI color sequences in `text`
	output. No other environment variables are read.

# FILES

_./.env_
	Default input file when no _FILE_ operand is supplied.

_./.envlint.schema_
	Conventional schema file path when passed to *--schema* (never loaded
	implicitly).

# EXAMPLES

Validate the default `.env` file in the current directory:

```
envlint
```

Validate multiple files against a schema and emit machine-readable JSON:

```
envlint --schema ./.envlint.schema --format json .env.local .env.production
```

Validate content piped via standard input in strict mode:

```
cat .env.example | envlint --strict -
```
