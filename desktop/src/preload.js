const { contextBridge } = require('electron');

contextBridge.exposeInMainWorld('codeReviewMaster', {
  platform: process.platform,
});
