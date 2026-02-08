# 🎯 Production Deployment Checklist

## Before Deployment

### Code & Configuration
- [ ] All code committed to Git
- [ ] `.env` file configured (not in Git)
- [ ] API URLs updated in frontend
- [ ] CORS settings configured for production domains
- [ ] Debug mode disabled (`DEBUG=false`)
- [ ] Secret keys generated (not default values)
- [ ] Database credentials secure
- [ ] Error handling tested

### Testing
- [ ] All unit tests pass
- [ ] Integration tests pass
- [ ] API endpoints tested
- [ ] Frontend builds without errors
- [ ] Detection works on test images
- [ ] Camera mode tested (if applicable)
- [ ] Mobile responsiveness checked
- [ ] Cross-browser testing done

### Security
- [ ] Environment variables in `.env` (not hardcoded)
- [ ] HTTPS/SSL certificate configured
- [ ] CORS properly restricted
- [ ] API rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] File upload size limits set
- [ ] SQL injection prevention (using ORM)
- [ ] XSS protection headers set

### Performance
- [ ] Images optimized
- [ ] Frontend build minified
- [ ] Gzip compression enabled
- [ ] Caching headers configured
- [ ] Database indexes created
- [ ] Static assets on CDN (optional)
- [ ] Models downloaded/available
- [ ] GPU support configured (if available)

---

## During Deployment

### Infrastructure
- [ ] Server/cloud platform selected
- [ ] Domain name purchased (if needed)
- [ ] DNS configured
- [ ] SSL certificate installed
- [ ] Firewall rules configured
- [ ] Ports opened (80, 443, or custom)
- [ ] Monitoring tools setup

### Application
- [ ] Backend deployed successfully
- [ ] Frontend deployed successfully
- [ ] Environment variables set
- [ ] Database migrated (if applicable)
- [ ] Static files served correctly
- [ ] Health check endpoint working
- [ ] Logs configured and accessible

### Verification
- [ ] Can access frontend URL
- [ ] Can access backend API docs
- [ ] Upload image works
- [ ] Detection returns results
- [ ] No console errors in browser
- [ ] API responds within acceptable time
- [ ] No server errors in logs

---

## After Deployment

### Monitoring
- [ ] Error tracking setup (Sentry, etc.)
- [ ] Performance monitoring active
- [ ] Uptime monitoring configured
- [ ] Log aggregation setup
- [ ] Alerts configured for errors
- [ ] Analytics tracking (optional)

### Documentation
- [ ] Deployment docs updated
- [ ] API documentation published
- [ ] User guide created
- [ ] Admin guide written
- [ ] Troubleshooting guide updated
- [ ] README updated with live URLs

### Backup & Recovery
- [ ] Database backup scheduled
- [ ] Model files backed up
- [ ] Configuration backed up
- [ ] Recovery procedure documented
- [ ] Disaster recovery plan created

### Maintenance
- [ ] Update schedule planned
- [ ] Dependency update strategy
- [ ] Security patch process defined
- [ ] Backup verification scheduled
- [ ] Performance review scheduled

---

## Service-Specific Checklists

### Docker Deployment
- [ ] Docker images built successfully
- [ ] docker-compose.yml configured
- [ ] Volumes for persistent data
- [ ] Network configuration correct
- [ ] Container health checks working
- [ ] Auto-restart policy set
- [ ] Resource limits configured

### Railway/Render Deployment
- [ ] GitHub repository connected
- [ ] Environment variables set in dashboard
- [ ] Build command configured
- [ ] Start command configured
- [ ] Health check path set
- [ ] Custom domain added (optional)
- [ ] Auto-deploy on push enabled

### AWS EC2 Deployment
- [ ] Instance type selected
- [ ] Security group configured
- [ ] SSH key pair created
- [ ] Elastic IP assigned (optional)
- [ ] Load balancer setup (for scale)
- [ ] Auto-scaling configured (optional)
- [ ] CloudWatch monitoring active

### Vercel (Frontend)
- [ ] Project connected to Git
- [ ] Build settings configured
- [ ] Environment variables set
- [ ] Custom domain added
- [ ] API routes proxied to backend
- [ ] Preview deployments working

---

## Common Issues & Solutions

### Issue: Port already in use
```bash
# Find and kill process
netstat -ano | findstr :8000  # Windows
lsof -ti:8000 | xargs kill -9  # Linux
```

### Issue: Docker build fails
```bash
# Clean rebuild
docker-compose down -v
docker system prune -a
docker-compose build --no-cache
```

### Issue: Frontend can't reach backend
- Check CORS settings in backend
- Verify API URL in frontend .env
- Check firewall rules
- Verify backend is running

### Issue: SSL certificate errors
```bash
# Renew Let's Encrypt cert
sudo certbot renew
sudo systemctl reload nginx
```

### Issue: Out of memory
- Increase server RAM
- Use smaller YOLO model (already using n)
- Enable swap space
- Optimize Docker memory limits

---

## Performance Targets

### Response Times
- [ ] API health check: < 100ms
- [ ] Object detection: < 2s (CPU) or < 500ms (GPU)
- [ ] Frontend page load: < 3s
- [ ] Image upload: < 5s for 5MB image

### Availability
- [ ] Uptime: > 99.9%
- [ ] Error rate: < 0.1%
- [ ] Successful detections: > 95%

### Capacity
- [ ] Concurrent users: 10+ (starter)
- [ ] Requests per minute: 100+
- [ ] Image processing queue: 50+

---

## Rollback Plan

### If deployment fails:
1. **Immediate**: Revert to previous version
   ```bash
   git revert HEAD
   docker-compose down
   docker-compose up -d
   ```

2. **Communication**: Notify users of temporary issue

3. **Investigation**: Check logs for root cause
   ```bash
   docker-compose logs -f
   ```

4. **Fix**: Apply hotfix or schedule proper fix

5. **Re-deploy**: After thorough testing

---

## Sign-Off

**Deployed by**: _________________  
**Date**: _________________  
**Version**: _________________  
**Environment**: [ ] Production [ ] Staging [ ] Development  

**Verified by**: _________________  
**Date**: _________________  

**Notes**:
_______________________________________________
_______________________________________________
_______________________________________________

---

## Quick Reference

### Useful Commands
```bash
# Check deployment status
docker-compose ps

# View logs
docker-compose logs -f [service-name]

# Restart service
docker-compose restart [service-name]

# Update and redeploy
git pull
docker-compose down
docker-compose up -d --build

# Check resource usage
docker stats

# Access container shell
docker-compose exec detection-app /bin/bash
```

### Important URLs
- Frontend: _______________
- Backend API: _______________
- API Docs: _______________
- Monitoring: _______________
- Logs: _______________

---

**Last Updated**: December 5, 2025  
**Checklist Version**: 1.0
