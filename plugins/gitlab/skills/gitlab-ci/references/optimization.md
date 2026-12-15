# Pipeline optimization

Compare job duration, queue time and the critical path for the same event.
An earlier start from `needs` changes the artifacts available to the job.
Check each required producer before removing a stage dependency.

Use [artifacts](https://docs.gitlab.com/ci/jobs/job_artifacts/) for required
build outputs. A [cache](https://docs.gitlab.com/ci/caching/) can be missing
on a fresh runner. Key dependency caches by the lockfile and relevant
platform or toolchain. Check cold and warm runs separately.

When narrowing job rules, compare the affected graph for branch and merge
request pipelines and any release or scheduled events that use the job.
Use measured runs to substantiate performance claims.
