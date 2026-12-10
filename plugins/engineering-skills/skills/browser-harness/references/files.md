# Uploads and downloads

- For a file input, use `upload_file(target, path)` with the authorized file's
  absolute path. Use a CSS selector for an input in the current document.
  For custom controls, find the underlying file input after opening the uploader.
  If the input is inside a frame or shadow root, look for its `backendDOMNodeId`
  in `cdp("Accessibility.getFullAXTree")` and pass that ID as `target`. If needed,
  confirm the node with `cdp("DOM.describeNode", backendNodeId=node_id)`.
  Verify the selected file in the UI before submitting.
- For a browser download, trigger it on the intended tab and check that the
  browser reports completion or the expected file finishes writing. Check
  the filename and location before handing off the file or retrying.
