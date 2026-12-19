# Security Policy

The analyzer reads Python source files without executing them. Do not run it against repositories containing secrets unless your local handling and access controls permit that processing. Do not publish source paths, dependency maps or analysis output from confidential repositories.

The tool rejects absolute and parent-traversal change paths and excludes common virtual-environment/cache directories. Static analysis cannot guarantee detection of dynamic imports, runtime loading or malicious behavior.
