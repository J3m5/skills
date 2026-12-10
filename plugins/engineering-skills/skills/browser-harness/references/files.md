# Uploads and downloads

- For a file input, use `upload_file(target, path)` with the authorized file's
  absolute path. Use a CSS selector for `target`, or a `backendNodeId` from the
  accessibility tree if a selector cannot reach the input in a frame or shadow
  root. For custom controls, find the underlying file input after opening the
  uploader. Verify the selected file in the UI before submitting.
- For a browser download, trigger it on the intended tab and check that the
  browser reports completion or the expected file finishes writing. Check
  the filename and location before handing off the file or retrying.
