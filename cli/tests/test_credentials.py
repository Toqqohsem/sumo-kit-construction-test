"""`sim` runs with Ahmad's own sign-in, which may be `aws login` (M4 docs/50, post-merge finding 1).

botocore's login credential provider needs the AWS CRT: without it, `load()` raises MissingDependencyException
("requires an additional dependency ... botocore[crt]") and every `sim` command fails before it reaches AWS.
The provider checks `botocore.compat.EC`, which is set only when awscrt (0.28.4 or later) imports and
`BOTO_DISABLE_CRT` is not `true`.
"""

from botocore.compat import EC


def test_aws_login_credentials_have_the_crt():
    assert EC is not None, (
        "botocore.compat.EC is None: install botocore[crt] (pinned in cli/pyproject.toml), "
        "or `sim` cannot read aws login credentials"
    )
