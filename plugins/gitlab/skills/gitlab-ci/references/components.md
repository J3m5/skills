# Includes and components

Resolve the pipeline from its entry file. Check the GitLab instance and
version before selecting a [component](https://docs.gitlab.com/ci/components/).
Prefer a reviewed release or exact revision. Check the component's
`spec:inputs` for required values, types and allowed options.

An included component merges into the consumer's configuration. Identically
named jobs can merge. For repeated components, expose distinct job names
through inputs. Check that the selected stage exists in the consumer.

For a missing include, compare the effective project, ref and file with
the permissions of the pipeline creator. A local checkout may contain newer
files than the ref GitLab resolves.

The optional [catalog search script](../scripts/catalog-search.sh) sends
queries to the public GitLab.com catalog. Use public search terms only.
For a private catalog, use the project's own GitLab instance.
