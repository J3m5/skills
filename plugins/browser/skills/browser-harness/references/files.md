# Uploads and downloads

## Uploads

Use the authorized file's absolute path. For custom controls, find the
underlying file input after opening the uploader. In the current CDP target,
pass a CSS selector or the input's `backendDOMNodeId` from
`cdp("Accessibility.getFullAXTree")` to `upload_file(target, path)`. If needed,
confirm the node with `cdp("DOM.describeNode", backendNodeId=node_id)`.
Verify the selected file in the UI before submitting.

### Iframe with its own CDP target

Find the frame target with `iframe_target(url_substr)` and attach with
`cdp("Target.attachToTarget", targetId=frame_target, flatten=True)`. Use the
returned `sessionId` as `session_id=` for `Accessibility.getFullAXTree`,
`DOM.describeNode`, and the file selection call. Read `backendDOMNodeId`
for the input from the frame's accessibility tree.

```python
cdp("DOM.setFileInputFiles", session_id=session_id, backendNodeId=node_id, files=[path])
```

Verify the selected file in the frame before submitting. Detach the frame
session in a `finally` block with `cdp("Target.detachFromTarget", sessionId=session_id)`.

## Downloads

Trigger the download on the intended tab and check that the browser reports
completion or the expected file finishes writing. Check the filename and
location before handing off the file or retrying.
