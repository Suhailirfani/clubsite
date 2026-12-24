/* ==========================================================================
   TPL SEASON 8 — PIXEL-EXACT NATIVE CANVAS 2D HD PLAYER CARD GENERATOR
   Eliminates html2canvas baseline shifts & renders Malayalam/English natively
   at 3x HD (1140 x 1650 px) with mathematical ink-box vertical centering.
   ========================================================================== */
(function () {
  function sanitizeFilename(str) {
    return (str || 'player')
      .trim()
      .replace(/[\\/:*?"<>|]+/g, '')
      .replace(/\s+/g, '_')
      .slice(0, 48);
  }

  function loadImage(src) {
    return new Promise((resolve) => {
      if (!src) return resolve(null);
      const img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = () => resolve(img);
      img.onerror = () => resolve(null);
      img.src = src;
    });
  }

  function roundedRectPath(ctx, x, y, w, h, r) {
    const radius = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.arcTo(x + w, y, x + w, y + h, radius);
    ctx.arcTo(x + w, y + h, x, y + h, radius);
    ctx.arcTo(x, y + h, x, y, radius);
    ctx.arcTo(x, y, x + w, y, radius);
    ctx.closePath();
  }

  // Draws text whose ACTUAL ink bounding box is vertically centered at `cy`
  function drawExactText(ctx, text, x, cy, align = 'center', maxWidth = null) {
    const str = String(text || '');
    ctx.textAlign = align;
    ctx.textBaseline = 'alphabetic';
    const m = ctx.measureText(str);
    const ascent = m.actualBoundingBoxAscent || 0;
    const descent = m.actualBoundingBoxDescent || 0;
    const y = (ascent || descent) ? cy + (ascent - descent) / 2 : cy;
    if (maxWidth && m.width > maxWidth) {
      ctx.fillText(str, x, y, maxWidth);
    } else {
      ctx.fillText(str, x, y);
    }
  }

  // Shrinks font size cleanly until text fits inside maxWidth
  function setFittedFont(ctx, weight, startSize, minSize, family, text, maxWidth) {
    let size = startSize;
    while (size > minSize) {
      ctx.font = `${weight} ${size}px ${family}`;
      if (ctx.measureText(text).width <= maxWidth) break;
      size -= 0.5;
    }
    ctx.font = `${weight} ${size}px ${family}`;
    return size;
  }

  // Draws an image with true CSS object-fit: cover + focal Y (0.15 = portrait top bias)
  function drawCoverImage(ctx, img, x, y, w, h, focusY = 0.18) {
    const imgRatio = img.naturalWidth / img.naturalHeight;
    const boxRatio = w / h;
    let sx = 0, sy = 0, sw = img.naturalWidth, sh = img.naturalHeight;

    if (imgRatio > boxRatio) {
      sw = img.naturalHeight * boxRatio;
      sx = (img.naturalWidth - sw) / 2;
    } else {
      sh = img.naturalWidth / boxRatio;
      sy = (img.naturalHeight - sh) * focusY;
    }
    ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
  }

  // Draws an image with true CSS object-fit: contain
  function drawContainImage(ctx, img, x, y, w, h) {
    const scale = Math.min(w / img.naturalWidth, h / img.naturalHeight);
    const dw = img.naturalWidth * scale;
    const dh = img.naturalHeight * scale;
    const dx = x + (w - dw) / 2;
    const dy = y + (h - dh) / 2;
    ctx.drawImage(img, dx, dy, dw, dh);
  }

  function extractDataFromElement(el) {
    const ds = el.dataset || {};
    return {
      code: ds.code || 'TPL8-001',
      name: ds.name || 'PLAYER',
      area: ds.area || '',
      position: ds.position || 'POS',
      positionLabel: ds.positionLabel || '',
      positionGroup: ds.positionGroup || 'attack',
      dob: ds.dob || '',
      membership: ds.membership || '',
      photo: ds.photo || '',
      crest: ds.crest || '/static/united_logo_b.png',
    };
  }

  async function renderTPLCardToBlob(data) {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }

    const [crestImg, photoImg] = await Promise.all([
      loadImage(data.crest),
      loadImage(data.photo),
    ]);

    const W = 380;
    const H = 556;
    const SCALE = 3; // 1140 x 1668 ultra-HD PNG

    const canvas = document.createElement('canvas');
    canvas.width = W * SCALE;
    canvas.height = H * SCALE;
    const ctx = canvas.getContext('2d');
    ctx.scale(SCALE, SCALE);

    // 1. Outer Card Clip + Midnight Stadium Background
    ctx.save();
    roundedRectPath(ctx, 2, 2, W - 4, H - 4, 24);
    ctx.clip();

    const baseGrad = ctx.createLinearGradient(0, 0, W * 0.28, H);
    baseGrad.addColorStop(0, '#0a183b');
    baseGrad.addColorStop(0.52, '#070e22');
    baseGrad.addColorStop(1, '#050710');
    ctx.fillStyle = baseGrad;
    ctx.fillRect(0, 0, W, H);

    // Ambient Stadium Radial Spotlights
    const glowBlue = ctx.createRadialGradient(W * 0.5, H * 0.18, 10, W * 0.5, H * 0.18, 220);
    glowBlue.addColorStop(0, 'rgba(14, 165, 255, 0.36)');
    glowBlue.addColorStop(1, 'rgba(14, 165, 255, 0)');
    ctx.fillStyle = glowBlue;
    ctx.fillRect(0, 0, W, H);

    const glowCrimson = ctx.createRadialGradient(W * 0.12, H * 0.88, 10, W * 0.12, H * 0.88, 185);
    glowCrimson.addColorStop(0, 'rgba(230, 30, 50, 0.25)');
    glowCrimson.addColorStop(1, 'rgba(230, 30, 50, 0)');
    ctx.fillStyle = glowCrimson;
    ctx.fillRect(0, 0, W, H);

    const glowGold = ctx.createRadialGradient(W * 0.88, H * 0.82, 10, W * 0.88, H * 0.82, 175);
    glowGold.addColorStop(0, 'rgba(255, 224, 26, 0.20)');
    glowGold.addColorStop(1, 'rgba(255, 224, 26, 0)');
    ctx.fillStyle = glowGold;
    ctx.fillRect(0, 0, W, H);

    // Subtle Diagonal Light Beams
    ctx.save();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.032)';
    ctx.lineWidth = 2;
    for (let i = -H; i < W + H; i += 22) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i - H * 0.62, H);
      ctx.stroke();
    }
    ctx.restore();

    // 2. TOP HEADER BAR (Crest | League + Season Pill | Player Code)
    // Crest on Left
    if (crestImg) {
      drawContainImage(ctx, crestImg, 16, 22, 46, 52);
    }

    // Player Code Badge on Right
    ctx.font = '700 10.5px "JetBrains Mono", monospace';
    const codeText = data.code;
    const codeW = Math.max(66, Math.ceil(ctx.measureText(codeText).width) + 18);
    const codeX = W - 16 - codeW;
    const codeY = 34;
    const codeH = 26;
    roundedRectPath(ctx, codeX, codeY, codeW, codeH, 9);
    ctx.fillStyle = '#070d1f';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 224, 26, 0.62)';
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.fillStyle = '#FFE01A';
    drawExactText(ctx, codeText, codeX + codeW / 2, codeY + codeH / 2, 'center');

    // Center League Title + Season 8 Pill (centered cleanly in remaining middle span)
    const centerLeft = 66;
    const centerRight = codeX - 8;
    const headerCx = (centerLeft + centerRight) / 2;
    const headerMaxW = centerRight - centerLeft;

    ctx.fillStyle = '#93c5fd';
    setFittedFont(ctx, 700, 8.8, 7.2, '"JetBrains Mono", monospace', 'UNITED THAZHAPRA PRESENTS', headerMaxW);
    drawExactText(ctx, 'UNITED THAZHAPRA PRESENTS', headerCx, 27, 'center');

    ctx.fillStyle = '#FFFFFF';
    setFittedFont(ctx, 900, 18.5, 13, '"Barlow Condensed", sans-serif', 'THAZHAPRA PREMIER LEAGUE', headerMaxW);
    drawExactText(ctx, 'THAZHAPRA PREMIER LEAGUE', headerCx, 48, 'center');

    // Red Season 8 Pill
    const seasonText = 'SEASON 8 • താര ലേലം';
    setFittedFont(ctx, 800, 9.8, 8, '"Noto Sans Malayalam", "Space Grotesk", sans-serif', seasonText, headerMaxW - 18);
    const seasonW = Math.min(headerMaxW, Math.ceil(ctx.measureText(seasonText).width) + 22);
    const seasonH = 22;
    const seasonX = headerCx - seasonW / 2;
    const seasonY = 63;
    roundedRectPath(ctx, seasonX, seasonY, seasonW, seasonH, 11);
    ctx.fillStyle = '#E61E32';
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    drawExactText(ctx, seasonText, headerCx, seasonY + seasonH / 2, 'center');

    // 3. PORTRAIT FRAME + PLAYER PHOTO + POSITION SHIELD (No Auction Fee!)
    const frameW = 224;
    const frameH = 236;
    const frameX = (W - frameW) / 2;
    const frameY = 102;

    // Outer gradient border shadow + gradient frame
    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.62)';
    ctx.shadowBlur = 24;
    ctx.shadowOffsetY = 10;
    const frameGrad = ctx.createLinearGradient(frameX, frameY, frameX + frameW, frameY + frameH);
    frameGrad.addColorStop(0, '#FFE01A');
    frameGrad.addColorStop(0.5, '#F59E0B');
    frameGrad.addColorStop(1, '#E61E32');
    roundedRectPath(ctx, frameX, frameY, frameW, frameH, 20);
    ctx.fillStyle = frameGrad;
    ctx.fill();
    ctx.restore();

    // Inner Portrait Photo
    const photoX = frameX + 4;
    const photoY = frameY + 4;
    const photoW = frameW - 8;
    const photoH = frameH - 8;
    ctx.save();
    roundedRectPath(ctx, photoX, photoY, photoW, photoH, 16);
    ctx.clip();
    ctx.fillStyle = '#0b142c';
    ctx.fillRect(photoX, photoY, photoW, photoH);
    if (photoImg) {
      drawCoverImage(ctx, photoImg, photoX, photoY, photoW, photoH, 0.16);
    } else {
      ctx.fillStyle = 'rgba(255,255,255,0.22)';
      ctx.font = '700 42px "Space Grotesk", sans-serif';
      drawExactText(ctx, data.position || 'UT', photoX + photoW / 2, photoY + photoH / 2, 'center');
    }
    ctx.restore();

    // Position Shield Badge (top-left of portrait, zero overlap)
    const shieldW = 58;
    const shieldH = 52;
    const shieldX = frameX - 14;
    const shieldY = frameY + 12;

    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.55)';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 6;
    const shieldGrad = ctx.createLinearGradient(shieldX, shieldY, shieldX + shieldW, shieldY + shieldH);
    let shieldTextColor = '#FFFFFF';
    if (data.positionGroup === 'gk') {
      shieldGrad.addColorStop(0, '#E61E32');
      shieldGrad.addColorStop(1, '#991B1B');
    } else if (data.positionGroup === 'defense') {
      shieldGrad.addColorStop(0, '#0EA5FF');
      shieldGrad.addColorStop(1, '#1D4ED8');
    } else {
      shieldGrad.addColorStop(0, '#FFE01A');
      shieldGrad.addColorStop(1, '#F59E0B');
      shieldTextColor = '#060914';
    }
    roundedRectPath(ctx, shieldX, shieldY, shieldW, shieldH, 12);
    ctx.fillStyle = shieldGrad;
    ctx.fill();
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = shieldTextColor;
    ctx.font = '900 22px "Barlow Condensed", sans-serif';
    drawExactText(ctx, data.position, shieldX + shieldW / 2, shieldY + 21, 'center');
    ctx.font = '700 8.5px "JetBrains Mono", monospace';
    drawExactText(ctx, 'POS', shieldX + shieldW / 2, shieldY + 41, 'center');

    // 4. PLAYER NAME & FULL POSITION PILL
    const displayName = (data.name || 'PLAYER').toUpperCase();
    ctx.fillStyle = '#FFFFFF';
    setFittedFont(ctx, 800, 25, 15, '"Noto Sans Malayalam", "Barlow Condensed", sans-serif', displayName, W - 40);
    drawExactText(ctx, displayName, W / 2, 366, 'center');

    const posFull = data.positionLabel || data.position;
    setFittedFont(ctx, 700, 12.5, 9.5, '"Noto Sans Malayalam", "Space Grotesk", sans-serif', posFull, W - 76);
    const posPillW = Math.min(W - 44, Math.ceil(ctx.measureText(posFull).width) + 32);
    const posPillH = 28;
    const posPillX = (W - posPillW) / 2;
    const posPillY = 384;
    roundedRectPath(ctx, posPillX, posPillY, posPillW, posPillH, 14);
    ctx.fillStyle = 'rgba(255, 224, 26, 0.14)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 224, 26, 0.5)';
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.fillStyle = '#FFE01A';
    drawExactText(ctx, posFull, W / 2, posPillY + posPillH / 2, 'center');

    // 5. METADATA BOXES (Area full width + DOB & Membership No.)
    const padX = 18;
    const boxFullW = W - padX * 2;

    // Area Box
    const areaY = 424;
    const areaH = 46;
    roundedRectPath(ctx, padX, areaY, boxFullW, areaH, 12);
    ctx.fillStyle = '#0c1633';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.13)';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#8fa3cc';
    ctx.font = '600 9px "Noto Sans Malayalam", "JetBrains Mono", monospace';
    drawExactText(ctx, 'ഏരിയ / AREA', W / 2, areaY + 14, 'center');

    ctx.fillStyle = '#FFFFFF';
    setFittedFont(ctx, 700, 13.5, 10, '"Noto Sans Malayalam", "Space Grotesk", sans-serif', data.area, boxFullW - 24);
    drawExactText(ctx, data.area, W / 2, areaY + 33, 'center');

    // Bottom 2 Boxes: DOB / AGE and MEMBERSHIP NO.
    const halfGap = 10;
    const halfW = (boxFullW - halfGap) / 2;
    const row2Y = 479;
    const row2H = 46;

    // Left Box: DOB / AGE
    roundedRectPath(ctx, padX, row2Y, halfW, row2H, 12);
    ctx.fillStyle = '#0c1633';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.13)';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#8fa3cc';
    ctx.font = '700 9px "JetBrains Mono", monospace';
    drawExactText(ctx, 'DOB / AGE', padX + halfW / 2, row2Y + 14, 'center');

    ctx.fillStyle = '#FFFFFF';
    setFittedFont(ctx, 700, 13, 9.5, '"Space Grotesk", sans-serif', data.dob, halfW - 18);
    drawExactText(ctx, data.dob, padX + halfW / 2, row2Y + 33, 'center');

    // Right Box: MEMBERSHIP NO.
    const rightBoxX = padX + halfW + halfGap;
    roundedRectPath(ctx, rightBoxX, row2Y, halfW, row2H, 12);
    ctx.fillStyle = '#0c1633';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.13)';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#8fa3cc';
    ctx.font = '700 9px "JetBrains Mono", monospace';
    drawExactText(ctx, 'MEMBERSHIP NO.', rightBoxX + halfW / 2, row2Y + 14, 'center');

    ctx.fillStyle = '#FFFFFF';
    setFittedFont(ctx, 700, 13.5, 9.5, '"JetBrains Mono", monospace', data.membership, halfW - 18);
    drawExactText(ctx, data.membership, rightBoxX + halfW / 2, row2Y + 33, 'center');

    // 6. FOOTER DIVIDER & META
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = 'rgba(255, 224, 26, 0.38)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padX, 535);
    ctx.lineTo(W - padX, 535);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#9bb0d9';
    ctx.font = '700 9px "JetBrains Mono", monospace';
    drawExactText(ctx, 'OFFICIAL PLAYER CARD', padX, 546, 'left');
    drawExactText(ctx, '30 DEC • 8:30 PM', W - padX, 546, 'right');

    ctx.restore(); // end inner clip

    // Crisp Outer Championship Gold Border
    roundedRectPath(ctx, 2, 2, W - 4, H - 4, 24);
    ctx.strokeStyle = '#FFE01A';
    ctx.lineWidth = 3;
    ctx.stroke();

    return new Promise((resolve, reject) => {
      canvas.toBlob((blob) => {
        if (blob) resolve(blob);
        else reject(new Error('Failed to encode PNG blob.'));
      }, 'image/png', 1.0);
    });
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      URL.revokeObjectURL(url);
      a.remove();
    }, 800);
  }

  // Download from a rendered .tpl-auction-card DOM element by ID
  window.downloadTPLCard = async function (cardId, filenameBase, btnEl) {
    const cardEl = document.getElementById(cardId);
    if (!cardEl) return;

    const originalHtml = btnEl ? btnEl.innerHTML : '';
    try {
      if (btnEl) {
        btnEl.disabled = true;
        btnEl.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating...';
      }
      const data = extractDataFromElement(cardEl);
      const blob = await renderTPLCardToBlob(data);
      triggerDownload(blob, `${sanitizeFilename(filenameBase)}.png`);
    } catch (err) {
      alert('Could not download card PNG: ' + err.message);
      console.error(err);
    } finally {
      if (btnEl) {
        btnEl.disabled = false;
        btnEl.innerHTML = originalHtml;
      }
    }
  };

  // Download directly from a button carrying data-* attributes (Player List Table)
  window.downloadTPLCardFromDataset = async function (btnEl, filenameBase) {
    if (!btnEl) return;
    const originalHtml = btnEl.innerHTML;
    try {
      btnEl.disabled = true;
      btnEl.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
      const data = extractDataFromElement(btnEl);
      const blob = await renderTPLCardToBlob(data);
      triggerDownload(blob, `${sanitizeFilename(filenameBase)}.png`);
    } catch (err) {
      alert('Could not download card PNG: ' + err.message);
      console.error(err);
    } finally {
      btnEl.disabled = false;
      btnEl.innerHTML = originalHtml;
    }
  };

  // Admin Bulk ZIP Download (works on BOTH Card Studio and Player List Table)
  window.downloadBulkTPLCards = async function (onlySelected) {
    if (typeof JSZip === 'undefined') {
      alert('ZIP library failed to load. Please refresh and try again.');
      return;
    }

    // Support both Card Studio items (.tpl-card-studio-item) and Table rows (.tpl-bulk-row)
    let items = Array.from(document.querySelectorAll('.tpl-card-studio-item'));
    if (!items.length) {
      items = Array.from(document.querySelectorAll('.tpl-bulk-row'));
    }

    const targets = onlySelected
      ? items.filter((item) => {
          const cb = item.querySelector('.tpl-card-select');
          return cb && cb.checked;
        })
      : items;

    if (!targets.length) {
      alert('No players selected to download. Tick at least one player checkbox or click Download ALL.');
      return;
    }

    const groupByPosCb = document.getElementById('groupByPosition');
    const groupByPos = Boolean(groupByPosCb && groupByPosCb.checked);

    const progressBox = document.getElementById('bulkProgress');
    const progressText = document.getElementById('bulkProgressText');
    const progressFill = document.getElementById('bulkProgressFill');
    const allBtn = document.getElementById('downloadAllZipBtn');
    const selBtn = document.getElementById('downloadSelectedZipBtn');

    if (allBtn) allBtn.disabled = true;
    if (selBtn) selBtn.disabled = true;
    if (progressBox) progressBox.classList.add('active');

    try {
      const zip = new JSZip();
      const rootFolder = zip.folder('TPL_Season8_Player_Cards');

      for (let i = 0; i < targets.length; i++) {
        const item = targets[i];
        const dataEl = item.querySelector('.tpl-auction-card') || item;
        const data = extractDataFromElement(dataEl);

        if (progressText) {
          progressText.textContent = `Generating HD Player Card ${i + 1} of ${targets.length} — ${data.code} (${data.name})...`;
        }
        if (progressFill) {
          progressFill.style.width = `${Math.round(((i + 1) / targets.length) * 90)}%`;
        }

        const blob = await renderTPLCardToBlob(data);
        const fileName = `${sanitizeFilename(data.code)}_${sanitizeFilename(data.name)}.png`;
        if (groupByPos && data.position) {
          rootFolder.folder(sanitizeFilename(data.position)).file(fileName, blob);
        } else {
          rootFolder.file(fileName, blob);
        }
      }

      if (progressText) progressText.textContent = 'Packaging ZIP archive...';
      if (progressFill) progressFill.style.width = '100%';

      const zipBlob = await zip.generateAsync({ type: 'blob' });
      const zipName = groupByPos
        ? 'TPL_Season8_Player_Cards_By_Position.zip'
        : 'TPL_Season8_Player_Cards.zip';
      triggerDownload(zipBlob, zipName);

      if (progressText) {
        progressText.textContent = `Done! Downloaded ${targets.length} HD Player Card(s) in ${zipName}`;
      }
    } catch (err) {
      alert('Bulk card download failed: ' + err.message);
      console.error(err);
    } finally {
      if (allBtn) allBtn.disabled = false;
      if (selBtn) selBtn.disabled = false;
    }
  };

  // Wire up select-all toggle & live registration card preview when DOM ready
  document.addEventListener('DOMContentLoaded', () => {
    const selectAllCb = document.getElementById('selectAllCards');
    const cardCbs = document.querySelectorAll('.tpl-card-select');
    const selectedCountEl = document.getElementById('selectedCount');

    const updateSelectedCount = () => {
      const checked = Array.from(cardCbs).filter((c) => c.checked).length;
      if (selectedCountEl) selectedCountEl.textContent = String(checked);
    };

    if (selectAllCb) {
      selectAllCb.addEventListener('change', () => {
        cardCbs.forEach((cb) => {
          cb.checked = selectAllCb.checked;
        });
        updateSelectedCount();
      });
    }
    cardCbs.forEach((cb) => cb.addEventListener('change', updateSelectedCount));
    updateSelectedCount();

    // Live Preview binding on Registration Page
    const nameInput = document.getElementById('id_name');
    const areaSelect = document.getElementById('id_area');
    const dobInput = document.getElementById('id_dob');
    const memInput = document.getElementById('id_membership_number');
    const posSelect = document.getElementById('id_position');
    const photoInput = document.getElementById('id_photo');

    const previewName = document.getElementById('previewName');
    const previewArea = document.getElementById('previewArea');
    const previewDob = document.getElementById('previewDob');
    const previewMem = document.getElementById('previewMem');
    const previewPosFull = document.getElementById('previewPosFull');
    const previewPosCode = document.getElementById('previewPosCode');
    const previewPosShield = document.getElementById('previewPosShield');
    const previewPhotoBg = document.getElementById('previewPhotoBg');
    const photoFileName = document.getElementById('tplPhotoFileName');

    if (nameInput && previewName) {
      nameInput.addEventListener('input', () => {
        previewName.textContent = nameInput.value.trim() || 'PLAYER NAME';
      });
    }

    if (areaSelect && previewArea) {
      const syncArea = () => {
        const opt = areaSelect.options[areaSelect.selectedIndex];
        previewArea.textContent = (opt && opt.value) ? opt.text : 'ഏരിയ തിരഞ്ഞെടുക്കുക';
      };
      areaSelect.addEventListener('change', syncArea);
      syncArea();
    }

    if (dobInput && previewDob) {
      const syncDob = () => {
        if (!dobInput.value) {
          previewDob.textContent = 'DD MMM YYYY';
          return;
        }
        const d = new Date(dobInput.value + 'T00:00:00');
        if (isNaN(d.getTime())) return;
        const formatted = d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
        const today = new Date();
        let age = today.getFullYear() - d.getFullYear();
        const m = today.getMonth() - d.getMonth();
        if (m < 0 || (m === 0 && today.getDate() < d.getDate())) age--;
        previewDob.textContent = age >= 1 && age <= 95 ? `${formatted} (${age}y)` : formatted;
      };
      dobInput.addEventListener('change', syncDob);
      syncDob();
    }

    if (memInput && previewMem) {
      const syncMem = () => {
        previewMem.textContent = memInput.value.trim() || 'UT-XXXX';
      };
      memInput.addEventListener('input', syncMem);
      syncMem();
    }

    if (posSelect && previewPosFull && previewPosCode && previewPosShield) {
      const syncPos = () => {
        const opt = posSelect.options[posSelect.selectedIndex];
        const code = (opt && opt.value) ? opt.value : 'POS';
        previewPosCode.textContent = code;
        previewPosFull.textContent = (opt && opt.value) ? opt.text : 'Select Position';
        previewPosShield.classList.remove('pos-attack', 'pos-defense', 'pos-gk');
        if (code === 'GK') previewPosShield.classList.add('pos-gk');
        else if (['CF', 'RW', 'LW'].includes(code)) previewPosShield.classList.add('pos-attack');
        else previewPosShield.classList.add('pos-defense');
      };
      posSelect.addEventListener('change', syncPos);
      syncPos();
    }

    if (photoInput && previewPhotoBg) {
      photoInput.addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        if (photoFileName) photoFileName.textContent = file.name;
        const reader = new FileReader();
        reader.onload = (ev) => {
          previewPhotoBg.style.backgroundImage = `url('${ev.target.result}')`;
          const ph = previewPhotoBg.querySelector('.tpl-card-photo-placeholder');
          if (ph) ph.style.display = 'none';
        };
        reader.readAsDataURL(file);
      });
    }

    // Optional Camera Capture inside TPL Registration
    const openCamBtn = document.getElementById('tplOpenCamBtn');
    const captureBtn = document.getElementById('tplCaptureBtn');
    const camVideo = document.getElementById('tplCamVideo');
    const camCanvas = document.getElementById('tplCamCanvas');
    let camStream = null;

    if (openCamBtn && captureBtn && camVideo && camCanvas && photoInput) {
      openCamBtn.addEventListener('click', async () => {
        try {
          camStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user' },
            audio: false,
          });
          camVideo.srcObject = camStream;
          camVideo.style.display = 'block';
          captureBtn.style.display = 'inline-flex';
          openCamBtn.style.display = 'none';
        } catch (err) {
          alert('Camera access unavailable. Please choose a photo from your device.');
        }
      });

      captureBtn.addEventListener('click', () => {
        camCanvas.width = camVideo.videoWidth;
        camCanvas.height = camVideo.videoHeight;
        camCanvas.getContext('2d').drawImage(camVideo, 0, 0);
        camCanvas.toBlob((blob) => {
          if (!blob) return;
          const file = new File([blob], 'tpl-player-photo.jpg', { type: 'image/jpeg' });
          const dt = new DataTransfer();
          dt.items.add(file);
          photoInput.files = dt.files;
          photoInput.dispatchEvent(new Event('change'));
        }, 'image/jpeg', 0.92);

        if (camStream) camStream.getTracks().forEach((t) => t.stop());
        camVideo.style.display = 'none';
        captureBtn.style.display = 'none';
        openCamBtn.style.display = 'inline-flex';
      });
    }
  });
})();
